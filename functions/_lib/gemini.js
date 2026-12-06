// Gemini 4 for the site chat helper (functions/api/chat.js).
//
// The chat keeps its conversation in the Claude (Anthropic Messages) format, because the browser stores it
// and sends it back. This file turns that history into a Gemini request, streams Gemini's answer, and hands
// back a Claude-shaped message ({ content, stop_reason }), so the rest of the chat works unchanged.
//
// Settings (Cloudflare Pages > Settings > Variables and secrets):
//   GEMINI_API_KEY         secret  Google AI Studio key. When it is set, the chat helper uses Gemini.
//   GEMINI_MODEL           text    optional, default gemini-4-carbon (the Gemini 4 model id)
//   GEMINI_QUESTION_MODEL  text    optional, a lighter Gemini model for plain questions (default: GEMINI_MODEL)
//   CHAT_PROVIDER          text    optional, "claude" switches the chat back to Claude without removing the key

export const GEMINI_DEFAULT_MODEL = "gemini-4-carbon";
const API = "https://generativelanguage.googleapis.com/v1beta/models";
// Gemini asks for the "thought signature" it gave each tool call to come back with that call. A call that has
// none (for example one Claude made earlier in the same chat) gets this documented placeholder instead.
const NO_SIGNATURE = "skip_thought_signature_validator";

export class GeminiError extends Error {
  constructor(message, status, streamed) {
    super(message);
    this.status = status;
    this.streamed = streamed;  // true once any text reached the browser: then it is too late to fall back
  }
}

export function useGemini(env) {
  return !!env.GEMINI_API_KEY && String(env.CHAT_PROVIDER || "").toLowerCase() !== "claude";
}

export function geminiModels(env) {
  const design = env.GEMINI_MODEL || GEMINI_DEFAULT_MODEL;
  return { design, question: env.GEMINI_QUESTION_MODEL || design };
}

// Gemini keeps its thought signature on the tool call; Claude refuses unknown fields. Remove it before Claude.
export function stripGeminiFields(messages) {
  return messages.map((m) => (m.role === "assistant" && Array.isArray(m.content) && m.content.some((c) => c.gemini_signature)
    ? { ...m, content: m.content.map((c) => { if (!c.gemini_signature) return c; const { gemini_signature, ...rest } = c; return rest; }) }
    : m));
}

function systemText(system) {
  if (typeof system === "string") return system;
  return (system || []).map((b) => b.text || "").join("\n\n");
}

function toolsFor(tools) {
  return [{ functionDeclarations: tools.map((t) => ({ name: t.name, description: t.description, parametersJsonSchema: t.input_schema })) }];
}

function resultText(content) {
  if (typeof content === "string") return content;
  return (content || []).map((c) => (c.type === "text" ? c.text : "")).join("\n");
}

// Claude-format history -> Gemini "contents".
export function toContents(messages) {
  const names = new Map();  // tool_use id -> tool name (Gemini answers a call by name)
  const contents = [];
  for (const m of messages) {
    const role = m.role === "assistant" ? "model" : "user";
    const blocks = typeof m.content === "string" ? [{ type: "text", text: m.content }] : (m.content || []);
    const parts = [];
    for (const b of blocks) {
      if (b.type === "text") {
        if (b.text) parts.push({ text: b.text });
      } else if (b.type === "image" && b.source && b.source.type === "base64") {
        parts.push({ inlineData: { mimeType: b.source.media_type, data: b.source.data } });
      } else if (b.type === "document" && b.source) {
        if (b.source.type === "base64") parts.push({ inlineData: { mimeType: b.source.media_type || "application/pdf", data: b.source.data } });
        else parts.push({ text: `[Document: ${b.title || "document"}]\n${b.source.data || ""}` });
      } else if (b.type === "tool_use") {
        names.set(b.id, b.name);
        parts.push({ functionCall: { id: b.id, name: b.name, args: b.input || {} }, thoughtSignature: b.gemini_signature || NO_SIGNATURE });
      } else if (b.type === "tool_result") {
        const out = resultText(b.content);
        parts.push({ functionResponse: { id: b.tool_use_id, name: names.get(b.tool_use_id) || "tool",
          response: b.is_error ? { error: out } : { result: out } } });
      }
      // thinking / redacted_thinking blocks are Claude-only and are left out.
    }
    if (!parts.length) continue;
    const last = contents[contents.length - 1];
    if (last && last.role === role) last.parts.push(...parts);
    else contents.push({ role, parts });
  }
  return contents;
}

const REFUSALS = new Set(["SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII", "RECITATION", "IMAGE_SAFETY"]);

// Streams one Gemini answer. onText(delta) is called for visible text, onToolStart(name) when a tool call
// arrives (return true to stop early, like the Claude path's hand-over). Returns a Claude-shaped message,
// or null when onToolStart stopped it.
// noTools: answer in words only (like Claude's tool_choice none). timeoutMs: give up after that long.
export async function geminiAsk({ env, model, system, tools, messages, maxTokens, onText, onToolStart, noTools = false, timeoutMs = 0 }) {
  const body = {
    systemInstruction: { parts: [{ text: systemText(system) }] },
    contents: toContents(messages),
    tools: toolsFor(tools),
    generationConfig: { maxOutputTokens: maxTokens },
    ...(noTools ? { toolConfig: { functionCallingConfig: { mode: "NONE" } } } : {}),
  };
  const ctrl = new AbortController();
  const timer = timeoutMs ? setTimeout(() => ctrl.abort(), timeoutMs) : null;
  const r = await fetch(`${API}/${encodeURIComponent(model)}:streamGenerateContent?alt=sse`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "x-goog-api-key": env.GEMINI_API_KEY },
    body: JSON.stringify(body),
    signal: ctrl.signal,
  });
  if (!r.ok) {
    let detail = "";
    try { const e = await r.json(); detail = (e.error && e.error.message) || ""; } catch { /* not JSON */ }
    throw new GeminiError(`${r.status}: ${detail || r.statusText}`.slice(0, 300), r.status, false);
  }
  const content = [];
  let text = "", finish = "", streamed = false, n = 0;
  const flushText = () => { if (text) { content.push({ type: "text", text }); text = ""; } };
  const reader = r.body.getReader();
  const dec = new TextDecoder();
  let buf = "";
  try {
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      buf += dec.decode(value, { stream: true });
      let i;
      while ((i = buf.indexOf("\n")) >= 0) {
        const line = buf.slice(0, i).trim();
        buf = buf.slice(i + 1);
        if (!line.startsWith("data:")) continue;
        let chunk;
        try { chunk = JSON.parse(line.slice(5)); } catch { continue; }
        if (chunk.error) throw new GeminiError(String(chunk.error.message || "Gemini error"), chunk.error.code, streamed);
        if (chunk.promptFeedback && chunk.promptFeedback.blockReason) finish = "SAFETY";
        const cand = (chunk.candidates || [])[0];
        if (!cand) continue;
        if (cand.finishReason) finish = cand.finishReason;
        for (const p of (cand.content && cand.content.parts) || []) {
          if (p.thought) continue;  // Gemini's own thinking is not shown
          if (p.functionCall) {
            flushText();
            const name = p.functionCall.name;
            if (onToolStart && onToolStart(name)) { ctrl.abort(); return null; }
            const block = { type: "tool_use", id: String(p.functionCall.id || `gm_${Date.now().toString(36)}_${n++}`).replace(/[^A-Za-z0-9_-]/g, "_"), name, input: p.functionCall.args || {} };
            if (p.thoughtSignature) block.gemini_signature = p.thoughtSignature;
            content.push(block);
          } else if (typeof p.text === "string" && p.text) {
            text += p.text;
            streamed = true;
            onText && onText(p.text);
          }
        }
      }
    }
  } catch (err) {
    if (err instanceof GeminiError) throw err;
    throw new GeminiError(String(err.message || err), 0, streamed);
  } finally {
    if (timer) clearTimeout(timer);
  }
  flushText();
  const usedTool = content.some((c) => c.type === "tool_use");
  const stop_reason = REFUSALS.has(finish) && !content.length ? "refusal"
    : finish === "MAX_TOKENS" ? "max_tokens"
    : usedTool ? "tool_use" : "end_turn";
  if (!content.length && stop_reason !== "refusal") content.push({ type: "text", text: "(No answer came back from Gemini. Try again.)" });
  return { role: "assistant", content, stop_reason };
}
