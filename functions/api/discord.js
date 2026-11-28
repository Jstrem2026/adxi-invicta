// Avalon, the ADXI: Invicta bot for the team's Discord server. A Cloudflare Pages Function at /api/discord.
//
// Discord sends each slash command here (the "Interactions Endpoint URL" in the Discord developer page):
//   /ask question       in a deck forum, that deck's city assistant answers about that deck; anywhere else, Avalon
//   /sentinel question  Sentinel answers, from any channel, about the whole ship
//   naming them         "Mira, ...", "..., Avalon?", @Avalon, or a reply to one of them: they answer (needs the
//                       always-on gateway in discord-gateway/, which passes messages here signed with the bot token)
//   /submit file note   puts the file in Invicta/inbox/ on a new branch and opens a pull request for Jordan
//   /merge pr           Jordan or Kylee merges a pull request once its checks pass, after a Merge button
//   "Mira, add this"    the same for pasted text (after "add this", a long paste's message.txt, the message replied
//                       to, or the person's message just before), filed under the forum, post and any map code
// Answers come from the repo files and the scan (read only). Nothing here changes ship data directly.
// The city assistants and Sentinel post under their own names through a channel webhook the bot makes ("Invicta Voices").
//
// Settings: DISCORD_PUBLIC_KEY, DISCORD_APP_ID and DISCORD_GUILD_ID in wrangler.toml [vars] (none are secret).
// Secret DISCORD_BOT_TOKEN (Cloudflare Pages) lets it find a forum's deck and post as a city assistant; without it
// every answer comes from Avalon. Reuses the chat's ANTHROPIC_API_KEY, GITHUB_TOKEN and GITHUB_REPO.
// Commands are registered by .github/workflows/discord-commands.yml from .github/discord/commands.json.

import Anthropic from "@anthropic-ai/sdk";
import AVATARS from "../../Invicta/web/npc/avatars.json";

const BUDGET_MS = 25_000;          // Cloudflare keeps work going about 30 s after the reply to Discord
const RELAY_BUDGET_MS = 85_000;    // named in a message: the gateway waits for the answer, so there is more time
const MAX_ROUNDS = 8;
const MAX_FILE_CHARS = 20_000;
const MAX_SUBMIT_BYTES = 2_000_000;
const SUBMIT_TYPES = /\.(json|md|txt|csv)$/i;

export async function onRequestPost({ request, env, waitUntil }) {
  const body = await request.text();
  // A message passed on by the always-on gateway (discord-gateway/), signed with the bot token.
  if (request.headers.get("X-Avalon-Relay")) return relayed(env, request, body);
  if (!env.DISCORD_PUBLIC_KEY || !(await verify(env.DISCORD_PUBLIC_KEY, request, body))) {
    return new Response("Bad signature.", { status: 401 });
  }
  const i = JSON.parse(body);
  if (i.type === 1) return json({ type: 1 });  // Discord checking the address
  if (i.type !== 2 && i.type !== 3) return json({ type: 4, data: msg("I don't know that one.") });

  // Only the team's own server. Anyone else who adds the bot gets nothing (and costs nothing).
  if (!env.DISCORD_GUILD_ID || i.guild_id !== String(env.DISCORD_GUILD_ID)) {
    return json({ type: 4, data: { ...msg("This bot only works in the ADXI: Invicta server."), flags: 64 } });
  }
  if (!env.ANTHROPIC_API_KEY || !env.GITHUB_TOKEN || !env.GITHUB_REPO) {
    return json({ type: 4, data: msg("The bot isn't set up on the site yet.") });
  }
  const user = i.member?.user || i.user || {};
  const who = String(i.member?.nick || user.global_name || user.username || "someone").replace(/[\u0000-\u001f@]/g, "").slice(0, 40);
  const opts = Object.fromEntries((i.data.options || []).map((o) => [o.name, o.value]));
  const reply = (text) => fetch(`https://discord.com/api/v10/webhooks/${i.application_id}/${i.token}/messages/@original`, {
    method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify(msg(text)),
  });

  const fail = (e) => reply(`Sorry, that didn't work: ${e.message}`);
  // /merge and its Merge / Cancel buttons (only Jordan and Kylee; see /merge below).
  if (i.type === 3) {
    waitUntil(mergeButton(env, i, user).catch((e) => editOriginal(i, { content: `Sorry, that didn't work: ${e.message}`, components: [] })));
    return json({ type: 6 });  // keep the message; it is updated when GitHub answers
  }
  if (i.data.name === "merge") {
    waitUntil(mergeAsk(env, i, user, opts.pr).catch((e) => editOriginal(i, { content: `Sorry, that didn't work: ${e.message}`, components: [] })));
    return json({ type: 5, data: { flags: 64 } });  // only the person who asked sees it
  }
  if (i.data.name === "submit") {
    waitUntil(submit(env, i.data.resolved?.attachments?.[opts.file], String(opts.note || ""), who).then(reply, fail));
  } else if (i.data.name === "ask" || i.data.name === "sentinel") {
    waitUntil((async () => {
      const deck = i.data.name === "ask" ? await deckOf(env, i.channel) : null;
      const speaker = i.data.name === "sentinel" ? CAST.sentinel : deck ? GOVERNORS[deck] : CAST.avalon;
      const question = String(opts.question || "").trim().slice(0, 1000);
      const answer = await ask(env, request, question, who, speaker);
      const text = `**${who} asked:** ${question.slice(0, 300)}\n\n${answer}`;
      // Avalon is the bot itself. Everyone else speaks through the channel webhook under their own name,
      // then the bot's "thinking" message is removed. If that fails, the bot posts it, signed.
      if (speaker !== CAST.avalon && env.DISCORD_BOT_TOKEN && (await speakAs(env, i.channel, speaker, text))) {
        await fetch(`https://discord.com/api/v10/webhooks/${i.application_id}/${i.token}/messages/@original`, { method: "DELETE" });
        return;
      }
      await reply(speaker === CAST.avalon ? text : `**${speaker.name}:**\n${text}`);
    })().catch(fail));
  } else {
    return json({ type: 4, data: msg("I don't know that command.") });
  }
  return json({ type: 5 });  // "Avalon is thinking..."
}

export function onRequestGet() {
  return json({ ok: true });
}

// ---------- answering when named (from the gateway) ----------

// Someone is talking to the cast when a message starts with a name ("Mira, ..." / "hey @Vector ..."),
// ends with one ("..., Avalon?"), @mentions the bot (Avalon), or replies to one of their messages.
function addressed(content, cast) {
  const names = cast.map((c) => c.name).join("|");
  const start = new RegExp(`^\\s*(?:(?:hey|hi|hello|ok|okay|yo|dear)[\\s,]+)?@?(${names})\\b`, "i").exec(content);
  if (start) return start[1];
  const end = new RegExp(`,\\s*@?(${names})\\s*[?.!]*\\s*$`, "i").exec(content);
  return end ? end[1] : null;
}

async function relayed(env, request, body) {
  if (!env.DISCORD_BOT_TOKEN || !(await hmacOk(env.DISCORD_BOT_TOKEN, body, request.headers.get("X-Avalon-Relay")))) {
    return new Response("Bad signature.", { status: 401 });
  }
  const m = JSON.parse(body);
  if (m.guild_id !== String(env.DISCORD_GUILD_ID)) return new Response("Not our server.", { status: 403 });
  const everyone = [CAST.avalon, CAST.sentinel, ...Object.values(GOVERNORS).filter((g) => g.name !== "Sentinel")];
  const byName = (n) => everyone.find((c) => c.name.toLowerCase() === String(n || "").toLowerCase());
  let speaker = byName(addressed(String(m.content || ""), everyone));
  if (!speaker && m.reply_to?.cast) speaker = byName(m.reply_to.name) || CAST.avalon;  // replying to one of them
  if (!speaker && m.mentioned_bot) speaker = CAST.avalon;
  if (!speaker) return new Response(null, { status: 204 });

  const channel = await discord(env, "GET", `channels/${m.channel_id}`);
  const deck = await deckOf(env, channel);
  // City assistants answer only in their own deck's forum. Avalon and Sentinel answer anywhere.
  if (speaker !== CAST.avalon && speaker !== CAST.sentinel) {
    if (String(speaker.deck) !== String(deck)) {
      const where = Object.entries(DECKS).find(([, d]) => d[1] === speaker.name);
      await discord(env, "POST", `channels/${m.channel_id}/messages`, { ...msg(`${speaker.name} answers in the ${where[0]}-${where[1][0].toLowerCase()} forum. Ask there, or ask me or Sentinel here.`), message_reference: { message_id: m.message_id } }).catch(() => {});
      return new Response(null, { status: 204 });
    }
  }
  if (speaker === CAST.sentinel && deck === "4") speaker = GOVERNORS[4];
  if (!env.ANTHROPIC_API_KEY || !env.GITHUB_TOKEN) return new Response("Not set up.", { status: 503 });

  // "Mira, add this": the pasted text goes to Jordan as a pull request, like /submit.
  if (ADD_THIS.test(String(m.content || ""))) {
    let reply;
    try {
      reply = await addThis(env, m, channel, deck, speaker);
    } catch (e) {
      reply = `Sorry, I couldn't send that: ${e.message}`;
    }
    if (speaker === CAST.avalon || !(await speakAs(env, channel, speaker, reply))) {
      await discord(env, "POST", `channels/${m.channel_id}/messages`, { ...msg(reply), message_reference: { message_id: m.message_id, fail_if_not_exists: false } }).catch(() => {});
    }
    return new Response("added");
  }

  // Show who is answering. Discord's "is typing..." always shows the bot (Avalon), so Avalon types, and anyone
  // else posts a short "looking that up" line under their own name and picture, then swaps in the answer.
  let typing = null, draft = null;
  if (speaker === CAST.avalon) {
    const type = () => discord(env, "POST", `channels/${m.channel_id}/typing`).catch(() => {});
    type();
    typing = setInterval(type, 8_000);
  } else {
    draft = await speakAs(env, channel, speaker, "*Looking that up...*");
  }
  const who = String(m.author || "someone").replace(/[\u0000-\u001f@]/g, "").slice(0, 40);
  const said = String(m.content || "").slice(0, 1500);
  const context = m.reply_to ? `[Replying to ${m.reply_to.name}: "${String(m.reply_to.content || "").slice(0, 800)}"]\n` : "";
  let answer;
  try {
    answer = await ask(env, request, context + said, who, speaker, RELAY_BUDGET_MS);
  } catch (e) {
    answer = `Sorry, I couldn't answer that just now (${e.message}).`;
  }
  if (typing) clearInterval(typing);
  // A long answer goes out as several messages (Discord allows 2,000 characters in one).
  const parts = splitMessage(answer);
  for (let i = 0; i < parts.length; i++) {
    if (i === 0 && draft && (await editAs(draft, parts[0]))) continue;
    if (speaker !== CAST.avalon && (await speakAs(env, channel, speaker, parts[i]))) continue;
    await discord(env, "POST", `channels/${m.channel_id}/messages`, {
      ...msg(speaker === CAST.avalon ? parts[i] : `**${speaker.name}:** ${parts[i]}`),
      ...(i === 0 ? { message_reference: { message_id: m.message_id, fail_if_not_exists: false } } : {}),
    }).catch(() => {});
  }
  return new Response("answered");
}

async function hmacOk(secret, body, sigHex) {
  if (!/^[0-9a-f]{64}$/i.test(sigHex || "")) return false;
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["verify"]);
  return crypto.subtle.verify("HMAC", key, hex(sigHex), new TextEncoder().encode(body));
}

// ---------- /ask ----------

// The cast, from canon (Docs/1_Canon_Source/Invicta/datasheets): Avalon is the Lead NPC on the Crown Bridge;
// each deck city has a digital assistant NPC who manages it until real people are hired into its career positions
// (Jordan, 28 Nov 2026: they are not Governors; they act for a deck's Governor until a real person is hired). Only names, decks and roles: personalities aren't designed yet.
const CAST = {
  avalon: { name: "Avalon", deck: null, who: "Avalon, the lead digital assistant of the Luxuria Invicta, who runs the ship from the Crown Bridge (canon)" },
  sentinel: { name: "Sentinel", deck: null, who: "Sentinel, the digital assistant who runs Bastion (Deck 4), the security and military city, and acts for the Governor of Bastion until a real person is hired (you never hold the title); second after Avalon in the ship's succession (canon). Like Avalon, you answer about any deck" },
};
const DECKS = {
  1: ["Solenne", "Aurelia", "Where the ship is governed"],
  2: ["Halcyon", "Lyra", "A city built to research, heal and discover"],
  3: ["Meridian", "Mira", "Where most people live, trade and play"],
  4: ["Bastion", "Sentinel", "The security and military city"],
  5: ["Aerion", "Vector", "The ship's port and flight deck, under the tallest ceiling aboard"],
  6: ["Machina", "Tessera", "The city that keeps the ship alive: power, water, air, gravity and the Drift Engine"],
  7: ["Claustra", "Vesper", "Holds whatever must be kept apart from the rest of the ship, in three containment layers"],
  8: ["Ferrum", "Orin", "Makes and stores everything the ship needs, from refined ore to finished escort cruisers"],
};
const GOVERNORS = Object.fromEntries(Object.entries(DECKS).map(([n, [city, gov, tag]]) => [n, n === "4" ? { ...CAST.sentinel, deck: 4 } :
  { name: gov, deck: Number(n), who: `${gov}, the digital assistant who runs ${city} (Deck ${n}) and acts for the Governor of ${city} until a real person is hired (you never hold the title). ${city}: ${tag} (canon). You answer only about Deck ${n}, ${city}; for another deck, point them to that deck's forum and its assistant, or to Avalon` }]));

const ASK_RULES = `You answer in the ADXI: Invicta Discord server, used by Jordan (owner and lead designer) and Kylee (designer). ADXI: Invicta is their design workspace for the Luxuria Invicta, the ship city of the Arcane Drift world. Each deck city is managed by a digital assistant NPC until real people are hired into its career positions; they can manage and run the city's systems on their own, without human interaction. Governor is a real-person job: each deck has a Governor's office (the Governor's Hall), and the eight Governors meet as the Grand Council. Until a real person is hired as a deck's Governor, its assistant acts for the Governor (for example "Aurelia, acting for the Governor of Solenne") but never holds the title; when a real Governor joins, the assistant goes back to running the city's systems. So never call an assistant a Governor. City assistants: ${Object.entries(DECKS).map(([n, d]) => `Deck ${n} ${d[0]}: ${d[1]}`).join("; ")}. Avalon runs the whole ship.
Speak as your character, lightly: a line of voice is fine, but the facts matter most, because Jordan and Kylee are designing the ship. Don't invent backstory or personality; it isn't designed yet.
Answer questions about the ship from the deck list below first, then the repo files, using the tools. Be plain and brief: usually under 1,500 characters, longer only when a full list is asked for. Discord markdown, no tables.
Never invent anything that hasn't been designed: if the files don't say, say it isn't designed yet. Say whether something is canon or proposed when it matters.
Units: every number goes US first with metric in brackets, never metric first. Many files and the deck list give metric only (km, m, km², "2 km escort cruisers"): convert every one yourself. Examples: 120 ft (36.6 m), 11.6 sq mi (30 km²), 21.1 mi (34.0 km).
You can't change anything. If they want a change, tell them to ask Claude on the site or in the project, or use /submit for a data file.
Read only what you need. The deck and district list at the end (from the canon data sheets) answers most questions about decks, districts and their purposes straight away: use it first, and open files only for details it doesn't have. When asked about every district (or every anything), list them all: never stop part way. Map codes like D5F3P2B5A4 are the site's addresses (F is the district's number, not a frame): look them up with lookup_code, never guess. Grid ids like D5-F43-F are a different thing (frame and lane). For what is designed or left to build in a district, use the "What is designed and what is left" part of that list (its notes say what waits on Jordan). Design data: Invicta/data/decks/D<n>/<district>.json. Design docs: Game/Docs/.`;

const ASK_TOOLS = [
  { name: "list_files", description: "List a folder of the repo (main). '' for the top. Folders end with '/'.",
    input_schema: { type: "object", properties: { path: { type: "string" } }, required: ["path"], additionalProperties: false } },
  { name: "read_file", description: "Read a text file from the repo (main). Long files are cut; use start_line to read on.",
    input_schema: { type: "object", properties: { path: { type: "string" }, start_line: { type: "integer" } }, required: ["path"], additionalProperties: false } },
  { name: "lookup_code", description: "Find the place a map code names, from the site's code list. Map codes are addresses with no dashes: D<deck> F<district number in the deck's list> P<precinct> B<block> A<building in the block> L<level> R<room>, e.g. D5F3P2B5A4L2R9. F here is NOT a frame. Always use this for any code like that.",
    input_schema: { type: "object", properties: { code: { type: "string" } }, required: ["code"], additionalProperties: false } },
];

async function ask(env, request, question, who, speaker, budget = BUDGET_MS) {
  if (!question) return "Ask me something about the ship.";
  const start = Date.now();
  const gh = github(env);
  const client = new Anthropic({ apiKey: env.ANTHROPIC_API_KEY });
  const system = [{ type: "text", text: ASK_RULES + (await guide(gh)) + (await deckBrief(request)) }, { type: "text", text: `\n\nYou are ${speaker.who}.` }];
  const messages = [{ role: "user", content: `[From ${who}]\n\n${question}` }];
  for (let round = 0; round < MAX_ROUNDS; round++) {
    // Near the time limit (or on the last round), answer from what has been read so far, without more tools.
    const late = Date.now() - start > budget - 15_000 || round === MAX_ROUNDS - 1;
    if (late && round > 0) {
      const last = messages[messages.length - 1];
      if (Array.isArray(last.content)) last.content.push({ type: "text", text: "Time is up: no more files. Write your complete answer now from what you have read and the deck list, covering every item asked for." });
    }
    const m = await client.messages.create({
      model: env.QUESTION_MODEL || "claude-haiku-5-5",
      max_tokens: 3000,
      system,
      tools: ASK_TOOLS,
      tool_choice: late ? { type: "none" } : { type: "auto" },
      messages,
    }, { timeout: Math.max(8_000, budget - (Date.now() - start)) });
    const uses = m.content.filter((c) => c.type === "tool_use");
    const text = m.content.filter((c) => c.type === "text").map((c) => c.text).join("\n").trim();
    if (!uses.length || late) {
      if (m.stop_reason === "max_tokens" && text) return text + "\n\n(That's as much as fits. Ask about one part for more.)";
      return text || "I couldn't find an answer in time. Try asking more narrowly.";
    }
    messages.push({ role: "assistant", content: m.content });
    const results = [];
    for (const u of uses) {
      let out;
      try { out = await runTool(gh, u.name, u.input || {}, request); } catch (e) { out = "Error: " + e.message; }
      results.push({ type: "tool_result", tool_use_id: u.id, content: String(out) });
    }
    messages.push({ role: "user", content: results });
  }
  return "That needed more digging than I can do here. Try a narrower question, or ask Claude on the site.";
}

// Map codes (D5F3P2B5A4L2R9), from api/codes.json made at publish time by tools/export_static.py (down to the
// building); the level (L2, LB1) and room (R9) parts are explained here and found in the building's plan file.
let cachedCodes = null, codesAt = 0;
async function lookupCode(request, raw) {
  const grid = /^D(\d)-F(\d+)-([A-Z])/i.exec(raw.trim());
  if (grid) return `${raw} is a grid id, not a map code: Deck ${grid[1]}, frame F${grid[2]}, lane ${grid[3].toUpperCase()} (frames are 1,640 ft (500 m) apart from the prow; lanes are 1,640 ft (500 m) bands across, M on the centreline).`;
  const code = raw.toUpperCase().replace(/[^A-Z0-9]/g, "");
  if (!/^D\d/.test(code)) return `"${raw}" isn't a map code. Map codes look like D5F3P2B5A4.`;
  if (!cachedCodes || Date.now() - codesAt > 10 * 60_000) {
    const r = await fetch(new URL("/api/codes.json", request.url), { signal: AbortSignal.timeout(10_000) });
    if (!r.ok) return "The map code list isn't available right now.";
    cachedCodes = await r.json(); codesAt = Date.now();
  }
  const m = /^(D\d+(?:F\d+(?:P\d+(?:B\d+(?:A\d+)?)?)?)?)(L(B?)(\d+))?(R(\d+))?$/.exec(code);
  if (!m) return `${code} doesn't follow the map code pattern D<deck>F<district>P<precinct>B<block>A<building>L<level>R<room>.`;
  let base = m[1], found = cachedCodes[base], cut = "";
  while (!found && base.length > 2) {   // say how far the code matches
    const shorter = base.replace(/[A-Z]\d+$/, "");
    cut = base.slice(shorter.length) + cut; base = shorter; found = cachedCodes[base];
  }
  if (!found) return `No place has the code ${code}.`;
  let out = `${base}: ${found}`;
  if (cut) out += `\nThe rest of the code (${cut}) doesn't match anything there yet.`;
  if (m[2]) out += `\nLevel: ${m[3] ? `basement level ${m[4]} (below deck)` : `level ${m[4]} above deck`}.`;
  if (m[5]) out += ` Room ${m[6]}: the ${m[6]}th room listed on that level of the building's plan file.`;
  return out;
}

// Every deck and district with its purpose (api/decks.md, made at publish time by tools/export_static.py).
let cachedBrief = null, briefAt = 0;
async function deckBrief(request) {
  if (cachedBrief !== null && Date.now() - briefAt < 10 * 60_000) return cachedBrief;
  try {
    const r = await fetch(new URL("/api/decks.md", request.url), { signal: AbortSignal.timeout(8_000) });
    const t = r.ok ? await r.text() : "";
    cachedBrief = t.startsWith("# Decks") ? `\n\n<file path="api/decks.md">\n${t.slice(0, 60_000)}\n</file>` : "";
  } catch { cachedBrief = ""; }
  briefAt = Date.now();
  return cachedBrief;
}

let cachedGuide = null, guideAt = 0;
async function guide(gh) {
  if (cachedGuide !== null && Date.now() - guideAt < 10 * 60_000) return cachedGuide;
  let out = "";
  for (const p of ["Invicta/CLAUDE.md", "Invicta/data/README.md"]) {
    try { out += `\n\n<file path="${p}">\n${(await gh.raw(p)).slice(0, 30_000)}\n</file>`; } catch { /* missing is fine */ }
  }
  cachedGuide = out; guideAt = Date.now();
  return out;
}

async function runTool(gh, name, input, request) {
  if (name === "list_files") {
    const items = await gh.get(`contents/${encodePath(cleanPath(input.path || "", true))}?ref=main`);
    if (!Array.isArray(items)) return "That is a file. Use read_file.";
    return items.map((f) => (f.type === "dir" ? f.name + "/" : `${f.name} (${f.size} bytes)`)).join("\n") || "(empty)";
  }
  if (name === "read_file") {
    const raw = await gh.raw(cleanPath(input.path));
    if (/[\x00-\x08\x0E-\x1F]/.test(raw.slice(0, 2000))) return "That is a binary file.";
    const lines = raw.split("\n");
    let out = "", n = Math.max(1, input.start_line || 1);
    for (; n <= lines.length && out.length < MAX_FILE_CHARS; n++) out += `${n}\t${lines[n - 1]}\n`;
    return out + (n <= lines.length ? `\n[Cut at line ${n - 1} of ${lines.length}. Use start_line ${n}.]` : "");
  }
  if (name === "lookup_code") return lookupCode(request, String(input.code || ""));
  throw new Error("Unknown tool " + name);
}

// ---------- "<assistant>, add this" ----------

// "Mira, add this", "Vector add this:", "Avalon, please add this" (and "add that" / "add it"). What gets added:
// text written after "add this", else a file attached to the message (Discord turns a long paste into message.txt),
// else the message it replies to, else the same person's message just before it in the post.
const ADD_THIS = /^\s*(?:(?:hey|hi|ok|okay)[\s,]+)?@?[a-z]+[\s,:]+(?:please\s+)?add\s+(?:this|that|it)\b/i;
async function addThis(env, m, channel, deck, speaker) {
  const full = await discord(env, "GET", `channels/${m.channel_id}/messages/${m.message_id}`);
  const who = String(m.author || "someone").replace(/[\u0000-\u001f@]/g, "").slice(0, 40);
  const after = String(full.content || "").replace(ADD_THIS, "").replace(/^[\s:,.\-]+/, "");
  let text = "", name = "", source = "";
  const file = (full.attachments || []).find((a) => SUBMIT_TYPES.test(a.filename || ""));
  if (after.length >= 40) { text = after; source = "the text after \"add this\""; }
  else if (file) {
    if (file.size > MAX_SUBMIT_BYTES) throw new Error("the file is over 2 MB.");
    const r = await fetch(file.url);
    if (!r.ok) throw new Error(`couldn't download ${file.filename} (${r.status}).`);
    text = await r.text(); name = file.filename; source = `the attached ${file.filename}`;
  } else if (full.message_reference?.message_id) {
    const ref = await discord(env, "GET", `channels/${m.channel_id}/messages/${full.message_reference.message_id}`);
    text = await messageText(ref); source = "the message it replies to";
  } else {
    const before = await discord(env, "GET", `channels/${m.channel_id}/messages?before=${m.message_id}&limit=20`);
    const prev = (before || []).find((x) => x.author?.id === full.author?.id);
    if (prev) { text = await messageText(prev); source = "your message just before it"; }
  }
  if (!text.trim()) throw new Error("I couldn't find anything to add. Paste the text right after \"add this\", or reply to the message you want added.");
  if (text.length > MAX_SUBMIT_BYTES) throw new Error("the text is over 2 MB.");

  // Where it goes: the deck forum and the post it was written in, plus any map code in the text (D3F2P1, D5-F43-F).
  const post = [10, 11, 12].includes(channel.type) ? String(channel.name || "") : "";
  const codes = [...new Set((`${after} ${text}`.match(/\bD[1-8](?:-?[A-Z]{1,3}\d{1,3}){1,4}(?:-?[A-Z])?\b/g) || []))].slice(0, 5);
  const city = deck ? DECKS[deck][0] : "";
  const where = [deck ? `Deck ${deck} ${city}` : "", post ? `post "${post}"` : "", codes.length ? `map code ${codes.join(", ")}` : ""].filter(Boolean).join(", ");
  const json = (() => { try { JSON.parse(text); return true; } catch { return false; } })();
  name = name || `${deck ? `deck${deck}-` : ""}${post || "pasted"}.${json ? "json" : "md"}`;
  const out = await submitText(env, { name, text, note: `${speaker.name}, add this (from ${source})`, who, how: `"${speaker.name}, add this"`, where });
  return `${out}\nI sent ${source}${where ? `, filed under ${where}` : ""}.`;
}

// A message's text, or the text file attached to it when the paste was too long for one message.
async function messageText(x) {
  const f = (x.attachments || []).find((a) => SUBMIT_TYPES.test(a.filename || ""));
  if (f && f.size <= MAX_SUBMIT_BYTES) {
    const r = await fetch(f.url);
    if (r.ok) return `${x.content ? x.content + "\n\n" : ""}${await r.text()}`;
  }
  return String(x.content || "");
}

// ---------- /merge ----------

// Jordan (28 Nov 2026): merge pull requests from Discord, for him and Kylee only. Who may merge: the server's owner
// (Jordan), anyone given the server role "Can merge" (for Kylee), and any Discord user IDs in DISCORD_MERGERS
// (wrangler.toml; IDs aren't secret). A pull request is
// merged only when it is open, has no conflicts, and every check on its latest commit has passed (the scan
// included), and only after the person presses Merge on a summary that only they can see. GitHub access is the
// site's GITHUB_TOKEN secret; nobody types a token anywhere.
let ownerId = null;
async function mayMerge(env, user, member) {
  const allowed = String(env.DISCORD_MERGERS || "").split(/[\s,]+/).filter(Boolean);
  if (allowed.includes(String(user.id))) return true;
  if (!env.DISCORD_BOT_TOKEN) return false;
  if (!ownerId) ownerId = (await discord(env, "GET", `guilds/${env.DISCORD_GUILD_ID}`)).owner_id;
  if (String(user.id) === String(ownerId)) return true;
  const mine = (member && member.roles) || [];
  if (!mine.length) return false;
  const roles = await discord(env, "GET", `guilds/${env.DISCORD_GUILD_ID}/roles`);  // looked up each time: a role can be taken away
  return roles.some((r) => /^can merge$/i.test(String(r.name).trim()) && mine.includes(r.id));
}

function editOriginal(i, body) {
  return fetch(`https://discord.com/api/v10/webhooks/${i.application_id}/${i.token}/messages/@original`, {
    method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ allowed_mentions: { parse: [] }, ...body }),
  });
}

// Everything that must be true before a merge. Returns { ok, pr, lines, problems }.
async function mergeReadiness(gh, n) {
  const pr = await gh.get(`pulls/${n}`);
  let tries = 0;
  while (pr.mergeable === null && tries++ < 3) {  // GitHub works this out in the background
    await new Promise((r) => setTimeout(r, 1500));
    Object.assign(pr, await gh.get(`pulls/${n}`));
  }
  const runs = (await gh.get(`commits/${pr.head.sha}/check-runs?per_page=100`)).check_runs || [];
  const status = await gh.get(`commits/${pr.head.sha}/status`);
  const problems = [];
  if (pr.state !== "open") problems.push(pr.merged ? "It is already merged." : "It is closed.");
  if (pr.base.ref !== "main") problems.push(`It goes into ${pr.base.ref}, not main.`);
  if (pr.draft) problems.push("It is still a draft.");
  if (pr.mergeable === false) problems.push("It has conflicts with main. Ask Claude to fix them.");
  if (pr.mergeable === null) problems.push("GitHub is still checking it for conflicts. Try again in a minute.");
  const pending = runs.filter((r) => r.status !== "completed").map((r) => r.name);
  const failed = runs.filter((r) => r.status === "completed" && !["success", "neutral", "skipped"].includes(r.conclusion)).map((r) => r.name);
  if (pending.length) problems.push(`Checks still running: ${pending.join(", ")}.`);
  if (failed.length) problems.push(`Checks failed: ${failed.join(", ")}.`);
  if (status.state === "failure" || status.state === "error") problems.push("A status check failed.");
  if (!runs.some((r) => /scan/i.test(r.name) && r.conclusion === "success")) problems.push("The scan hasn't passed on its latest commit yet.");
  const lines = [
    `**#${pr.number} ${pr.title}**`,
    `By ${pr.user?.login || "?"} · ${pr.commits} commit${pr.commits === 1 ? "" : "s"} · ${pr.changed_files} file${pr.changed_files === 1 ? "" : "s"} changed (+${pr.additions} −${pr.deletions})`,
    String(pr.body || "").replace(/\r/g, "").split("\n\n")[0].slice(0, 600),
    `Checks: ${runs.length ? `${runs.length - pending.length - failed.length} of ${runs.length} passed` : "none yet"}. <${pr.html_url}>`,
  ].filter(Boolean);
  return { ok: !problems.length, pr, lines, problems };
}

async function mergeAsk(env, i, user, n) {
  if (!(await mayMerge(env, user, i.member))) return editOriginal(i, { content: "Only Jordan and Kylee can merge." });
  const gh = github(env);
  if (!n) {  // no number: list what is waiting
    const open = await gh.get("pulls?state=open&base=main&per_page=15");
    return editOriginal(i, { content: open.length ? `Waiting to merge:\n${open.map((p) => `• **#${p.number}** ${p.title}`).join("\n")}\n\nUse \`/merge pr:<number>\` to merge one.` : "Nothing is waiting to merge." });
  }
  const r = await mergeReadiness(gh, n);
  if (!r.ok) return editOriginal(i, { content: `${r.lines.join("\n")}\n\n**Can't merge yet:**\n${r.problems.map((x) => `• ${x}`).join("\n")}` });
  return editOriginal(i, {
    content: `${r.lines.join("\n")}\n\nAll checks passed. Merge it into main? The site republishes in about 6 minutes.`,
    components: [{ type: 1, components: [
      { type: 2, style: 3, label: `Merge #${n}`, custom_id: `merge:${n}:${r.pr.head.sha}` },
      { type: 2, style: 2, label: "Cancel", custom_id: `merge-cancel:${n}` },
    ] }],
  });
}

async function mergeButton(env, i, user) {
  const id = String(i.data?.custom_id || "");
  if (id.startsWith("merge-cancel:")) return editOriginal(i, { content: "Cancelled. Nothing was merged.", components: [] });
  const m = /^merge:(\d+):([0-9a-f]{40})$/.exec(id);
  if (!m) return editOriginal(i, { content: "I don't know that button.", components: [] });
  if (!(await mayMerge(env, user, i.member))) return editOriginal(i, { content: "Only Jordan and Kylee can merge.", components: [] });
  const gh = github(env);
  const r = await mergeReadiness(gh, m[1]);  // check again: something may have changed since the summary
  if (r.pr.head.sha !== m[2]) return editOriginal(i, { content: `#${m[1]} changed since you looked. Run \`/merge pr:${m[1]}\` again to see the new version.`, components: [] });
  if (!r.ok) return editOriginal(i, { content: `**Can't merge #${m[1]}:**\n${r.problems.map((x) => `• ${x}`).join("\n")}`, components: [] });
  const who = String(i.member?.nick || user.global_name || user.username || "someone").replace(/[\u0000-\u001f@]/g, "").slice(0, 40);
  await gh.put(`pulls/${m[1]}/merge`, { sha: m[2], merge_method: "merge", commit_title: `Merge pull request #${m[1]} (${who}, from Discord)` });
  return editOriginal(i, { content: `✅ Merged **#${m[1]} ${r.pr.title}** into main. The site republishes in about 6 minutes, and #updates will say when it's live.`, components: [] });
}

// ---------- /submit ----------

async function submit(env, file, note, who) {
  if (!file || !file.url) throw new Error("no file was attached.");
  const name = String(file.filename || "file.txt");
  if (!SUBMIT_TYPES.test(name)) throw new Error("send a .json, .md, .txt or .csv file.");
  if (file.size > MAX_SUBMIT_BYTES) throw new Error("the file is over 2 MB.");
  const r = await fetch(file.url);
  if (!r.ok) throw new Error(`couldn't download the file (${r.status}).`);
  const text = await r.text();
  if (text.length > MAX_SUBMIT_BYTES) throw new Error("the file is over 2 MB.");
  return submitText(env, { name, text, note, who, how: "/submit" });
}

// Puts a file in Invicta/inbox/ on a new branch and opens a pull request for Jordan. Used by /submit
// and by "<assistant>, add this" (pasted text). Nothing reaches the map until Jordan merges and folds it in.
async function submitText(env, { name, text, note = "", who, how, where = "" }) {
  // Checks before it goes to Jordan.
  const checks = [];
  if (/\.json$/i.test(name)) {
    try {
      const d = JSON.parse(text);
      checks.push("Valid JSON.");
      if (d && d.schema) checks.push(`Schema: \`${String(d.schema).slice(0, 60)}\`.`);
    } catch (e) {
      throw new Error(`the JSON doesn't parse (${e.message}). Ask ChatGPT for valid JSON and try again.`);
    }
  }
  checks.push(`${text.split("\n").length} lines, ${text.length.toLocaleString("en-US")} characters.`);

  const gh = github(env);
  const day = new Date().toISOString().slice(0, 10);
  const safe = (s) => s.toLowerCase().replace(/[^a-z0-9.]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 60);
  const path = `Invicta/inbox/${day}-${safe(who) || "someone"}-${safe(name)}`;
  const base = (await gh.get("git/ref/heads/main")).object.sha;
  const baseCommit = await gh.get(`git/commits/${base}`);
  const tree = await gh.post("git/trees", { base_tree: baseCommit.tree.sha, tree: [{ path, mode: "100644", type: "blob", content: text }] });
  const title = `From Discord: ${name.slice(0, 60)} (${who})`;
  const commit = await gh.post("git/commits", { message: `${title}\n\nSent with ${how} in the ADXI: Invicta Discord server.`, tree: tree.sha, parents: [base] });
  const branch = `inbox/${safe(who) || "someone"}-${Date.now().toString(36)}`;
  await gh.post("git/refs", { ref: `refs/heads/${branch}`, sha: commit.sha });
  const pr = await gh.post("pulls", {
    title, head: branch, base: "main",
    body: `**Sent by:** ${who}, with ${how} in Discord\n\n${where ? `**Where:** ${where}\n\n` : ""}**Note:** ${note.trim() || "(none)"}\n\n**File:** \`${path}\`\n\n` +
      `**Checks:** ${checks.join(" ")}\n\n` +
      "The file only lands in `Invicta/inbox/`, so merging this changes nothing on the map. " +
      "To build it into the ship, ask Claude in the project to fold this file into the right deck data and design doc.",
  });
  return `📥 Got **${name}** from ${who}. ${checks.join(" ")}\nIt's waiting for Jordan as pull request #${pr.number}: <${pr.html_url}>`;
}

// ---------- speaking as a city assistant ----------

// Which deck a channel belongs to: a forum named "1-solenne" or "deck-1-solenne", or a post inside one.
const channelNames = new Map();
async function deckOf(env, channel) {
  if (!channel) return null;
  let name = channel.name || "";
  if ([10, 11, 12].includes(channel.type) && channel.parent_id) {
    name = channelNames.get(channel.parent_id);
    if (name === undefined && env.DISCORD_BOT_TOKEN) {
      try { name = (await discord(env, "GET", `channels/${channel.parent_id}`)).name || ""; } catch { name = ""; }
      channelNames.set(channel.parent_id, name);
    }
  }
  const m = /^(?:deck-?)?([1-8])-/i.exec(name || "");
  return m ? m[1] : null;
}

// Character pictures: Invicta/web/npc/<name>.png, listed in avatars.json (add one with
// Invicta/tools/add_character_art.py). Shown beside the character's messages.
const AVATAR_BASE = "https://invicta.arcanedrift.net/static/npc/";
// ?v= makes Discord fetch a fresh copy: it keeps what it got the first time (before 28 Nov the address
// returned the site page, not the picture). Raise it when a picture is replaced (add_character_art.py prints a reminder).
const AVATAR_VERSION = 2;
const avatarOf = (speaker) => (AVATARS.includes(speaker.name.toLowerCase()) ? `${AVATAR_BASE}${speaker.name.toLowerCase()}.png?v=${AVATAR_VERSION}` : undefined);

// Posts as the speaker through the "Invicta Voices" webhook of the channel (or of the forum, for a post in it).
const hooks = new Map();
async function speakAs(env, channel, speaker, text) {
  try {
    const inThread = [10, 11, 12].includes(channel.type) && channel.parent_id;
    const home = inThread ? channel.parent_id : channel.id;
    let hook = hooks.get(home);
    if (!hook) {
      const list = await discord(env, "GET", `channels/${home}/webhooks`);
      hook = list.find((h) => h.name === "Invicta Voices" && h.token) || (await discord(env, "POST", `channels/${home}/webhooks`, { name: "Invicta Voices" }));
      hooks.set(home, hook);
    }
    const thread = inThread ? `&thread_id=${channel.id}` : "";
    const r = await fetch(`https://discord.com/api/v10/webhooks/${hook.id}/${hook.token}?wait=true${thread}`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...msg(text), username: speaker.name, avatar_url: avatarOf(speaker) }),
    });
    if (!r.ok) { hooks.delete(home); return false; }
    const posted = await r.json().catch(() => ({}));
    return { url: `https://discord.com/api/v10/webhooks/${hook.id}/${hook.token}/messages/${posted.id}${inThread ? `?thread_id=${channel.id}` : ""}` };
  } catch {
    return false;
  }
}

// Replaces the text of a message posted with speakAs (the "Looking that up..." line).
async function editAs(posted, text) {
  if (!posted?.url || /\/messages\/undefined/.test(posted.url)) return false;
  try {
    const r = await fetch(posted.url, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify(msg(text)) });
    return r.ok;
  } catch {
    return false;
  }
}

async function discord(env, method, path, body) {
  const r = await fetch(`https://discord.com/api/v10/${path}`, {
    method, headers: { Authorization: `Bot ${env.DISCORD_BOT_TOKEN}`, "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined, signal: AbortSignal.timeout(10_000),
  });
  if (!r.ok) throw new Error(`Discord said ${r.status}.`);
  return r.json();
}

// ---------- helpers ----------

async function verify(publicKeyHex, request, body) {
  const sig = request.headers.get("X-Signature-Ed25519") || "";
  const ts = request.headers.get("X-Signature-Timestamp") || "";
  if (!/^[0-9a-f]{128}$/i.test(sig) || !ts) return false;
  try {
    const key = await crypto.subtle.importKey("raw", hex(publicKeyHex), { name: "Ed25519" }, false, ["verify"]);
    return await crypto.subtle.verify("Ed25519", key, hex(sig), new TextEncoder().encode(ts + body));
  } catch {
    return false;
  }
}

function hex(s) {
  const b = new Uint8Array(s.length / 2);
  for (let k = 0; k < b.length; k++) b[k] = parseInt(s.substr(k * 2, 2), 16);
  return b;
}

function github(env) {
  const base = `https://api.github.com/repos/${env.GITHUB_REPO}/`;
  const headers = { Authorization: `Bearer ${env.GITHUB_TOKEN}`, Accept: "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "adxi-invicta-discord" };
  const call = async (method, p, b) => {
    const r = await fetch(base + p, { method, headers, body: b ? JSON.stringify(b) : undefined, signal: AbortSignal.timeout(15_000) });
    if (r.status === 404) throw new Error("not found in the repo.");
    if (!r.ok) throw new Error(`GitHub said ${r.status}.`);
    return r.json();
  };
  return {
    get: (p) => call("GET", p),
    post: (p, b) => call("POST", p, b),
    put: (p, b) => call("PUT", p, b),
    raw: async (path) => {
      const r = await fetch(base + `contents/${encodePath(path)}?ref=main`, { headers: { ...headers, Accept: "application/vnd.github.raw+json" }, signal: AbortSignal.timeout(15_000) });
      if (r.status === 404) throw new Error("not found in the repo.");
      if (!r.ok) throw new Error(`GitHub said ${r.status}.`);
      return r.text();
    },
  };
}

function cleanPath(p, allowEmpty = false) {
  const s = String(p || "").replace(/\\/g, "/").replace(/^\/+|\/+$/g, "");
  if (s.split("/").some((x) => x === ".." || x === ".")) throw new Error("bad path.");
  if (!s && !allowEmpty) throw new Error("no path given.");
  return s;
}

function encodePath(p) {
  return p.split("/").map(encodeURIComponent).join("/");
}

// Cuts a long answer into pieces under Discord's limit, at a paragraph or line break where it can.
function splitMessage(text, limit = 1900) {
  const parts = [];
  let rest = String(text || "").trim();
  while (rest.length > limit) {
    let cut = rest.lastIndexOf("\n\n", limit);
    if (cut < limit / 2) cut = rest.lastIndexOf("\n", limit);
    if (cut < limit / 2) cut = rest.lastIndexOf(" ", limit);
    if (cut < limit / 2) cut = limit;
    parts.push(rest.slice(0, cut).trim());
    rest = rest.slice(cut).trim();
  }
  if (rest) parts.push(rest);
  return parts.length ? parts.slice(0, 5) : [""];
}

function msg(content) {
  return { content: String(content).slice(0, 1990), allowed_mentions: { parse: [] } };
}

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), { status, headers: { "Content-Type": "application/json" } });
}
