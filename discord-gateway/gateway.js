// Avalon's always-on ear for the ADXI: Invicta Discord server.
// One Durable Object holds the Discord gateway connection. For each new message in the team's server that
// might be talking to the cast (names Avalon, Sentinel or a city assistant, @mentions the bot, or replies to one of
// them), it sends the message to the site, signed with an HMAC of the bot token. The site decides who answers.
// A cron trigger pokes it every minute, so it reconnects by itself after Cloudflare restarts it.

const INTENTS = 1 | 512 | 32768;  // GUILDS, GUILD_MESSAGES, MESSAGE_CONTENT
const CAST = /\b(avalon|sentinel|aurelia|lyra|mira|vector|tessera|vesper|orin)\b/i;
// Watchdog (Jordan, 6 Dec 2026: Mira stayed on "Looking that up..." for hours). Every message passed to the site is
// written down with a deadline. If the site hasn't answered by then (it was stopped, or this object restarted),
// an alarm replaces the "Looking that up..." line with a short apology, so a question never hangs.
const SITE_WAIT_MS = 8 * 60_000;     // the site gives a change request up to about 6.5 minutes
const STOPPED = "Sorry, I stopped before I could finish that: the work was cut off partway. Nothing was changed unless a pull request link appears above. Ask again, or ask for it in smaller steps (for example one area at a time).";

export default {
  async scheduled(event, env, ctx) {
    ctx.waitUntil(env.GATEWAY.get(env.GATEWAY.idFromName("main")).fetch("https://gateway/poke"));
  },
  async fetch(request, env) {
    if (new URL(request.url).pathname === "/status") {
      return env.GATEWAY.get(env.GATEWAY.idFromName("main")).fetch("https://gateway/status");
    }
    return new Response("Avalon's gateway. Nothing to see here.", { status: 404 });
  },
};

export class Gateway {
  constructor(state, env) {
    this.state = state;
    this.env = env;
    this.ws = null;
    this.seq = null;
    this.botId = null;
    this.lastAck = 0;
    this.timer = null;
    this.connectedAt = 0;
  }

  async fetch(request) {
    const path = new URL(request.url).pathname;
    if (path === "/status") {
      return Response.json({ connected: !!this.ws, since: this.connectedAt ? new Date(this.connectedAt).toISOString() : null });
    }
    // Reconnect if the socket is gone or has stopped answering heartbeats.
    if (!this.ws || (this.lastAck && Date.now() - this.lastAck > 120_000)) await this.connect();
    return new Response("ok");
  }

  async connect() {
    if (!this.env.DISCORD_BOT_TOKEN) return;
    try { this.ws?.close(1000); } catch { /* already closed */ }
    this.ws = null;
    clearInterval(this.timer);
    const r = await fetch("https://gateway.discord.gg/?v=10&encoding=json", { headers: { Upgrade: "websocket" } });
    const ws = r.webSocket;
    if (!ws) throw new Error("Discord didn't open a websocket (" + r.status + ")");
    ws.accept();
    this.ws = ws;
    this.connectedAt = Date.now();
    this.lastAck = Date.now();
    ws.addEventListener("message", (e) => this.onMessage(JSON.parse(e.data)).catch((err) => console.log("message error", err.message)));
    ws.addEventListener("close", (e) => { console.log("gateway closed", e.code, e.reason); if (this.ws === ws) { this.ws = null; clearInterval(this.timer); } });
    ws.addEventListener("error", () => { if (this.ws === ws) { this.ws = null; clearInterval(this.timer); } });
  }

  send(op, d) {
    this.ws?.send(JSON.stringify({ op, d }));
  }

  async onMessage(p) {
    if (p.s != null) this.seq = p.s;
    if (p.op === 10) {  // Hello: start heartbeats, then identify
      clearInterval(this.timer);
      this.timer = setInterval(() => this.send(1, this.seq), p.d.heartbeat_interval);
      this.send(2, { token: this.env.DISCORD_BOT_TOKEN, intents: INTENTS, properties: { os: "cloudflare", browser: "invicta", device: "invicta" } });
    } else if (p.op === 11) {
      this.lastAck = Date.now();
    } else if (p.op === 1) {
      this.send(1, this.seq);
    } else if (p.op === 7 || p.op === 9) {  // Reconnect / invalid session: start again
      await this.connect();
    } else if (p.op === 0 && p.t === "READY") {
      this.botId = p.d.user.id;
    } else if (p.op === 0 && p.t === "MESSAGE_CREATE") {
      await this.onDiscordMessage(p.d);
    }
  }

  async onDiscordMessage(m) {
    if (m.author?.bot || m.webhook_id || m.guild_id !== String(this.env.DISCORD_GUILD_ID)) return;
    const content = String(m.content || "");
    const mentioned = this.botId && (m.mentions || []).some((u) => u.id === this.botId);
    const ref = m.referenced_message;
    const replyToCast = ref && (ref.webhook_id || ref.author?.id === this.botId);
    if (!mentioned && !replyToCast && !CAST.test(content)) return;
    const body = JSON.stringify({
      relay: 1,
      guild_id: m.guild_id,
      channel_id: m.channel_id,
      message_id: m.id,
      content: content.slice(0, 2000),
      author: m.member?.nick || m.author.global_name || m.author.username,
      mentioned_bot: !!mentioned,
      reply_to: ref ? { name: ref.author?.username || "", content: String(ref.content || "").slice(0, 1500), cast: !!replyToCast } : null,
    });
    const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(this.env.DISCORD_BOT_TOKEN), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
    const sig = [...new Uint8Array(await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(body)))].map((b) => b.toString(16).padStart(2, "0")).join("");
    const job = `job:${m.id}`;
    await this.state.storage.put(job, { channel_id: m.channel_id, message_id: m.id, due: Date.now() + SITE_WAIT_MS + 60_000 });
    await this.armAlarm();
    let ok = false;
    try {
      const r = await fetch(this.env.SITE_URL, { method: "POST", headers: { "Content-Type": "application/json", "X-Avalon-Relay": sig }, body, signal: AbortSignal.timeout(SITE_WAIT_MS) });
      ok = r.ok;
      if (!r.ok) console.log("site said", r.status, await r.text());
      else await r.text();
    } catch (err) {
      console.log("site call failed", err.message);
    }
    // The site answered (or refused for a reason it already posted): nothing to watch. Otherwise apologise now.
    if (!ok) await this.giveUp({ channel_id: m.channel_id, message_id: m.id }).catch((e) => console.log("give up failed", e.message));
    await this.state.storage.delete(job);
  }

  async armAlarm() {
    const jobs = await this.state.storage.list({ prefix: "job:" });
    let next = Infinity;
    for (const j of jobs.values()) next = Math.min(next, j.due);
    if (next < Infinity) await this.state.storage.setAlarm(next);
  }

  // Runs even after this object restarts: any job past its deadline gets its apology.
  async alarm() {
    const jobs = await this.state.storage.list({ prefix: "job:" });
    for (const [key, j] of jobs) {
      if (j.due > Date.now()) continue;
      await this.giveUp(j).catch((e) => console.log("give up failed", e.message));
      await this.state.storage.delete(key);
    }
    await this.armAlarm();
    // Restarted by the alarm: make sure Discord is connected again too.
    if (!this.ws) await this.connect().catch(() => {});
  }

  async discord(method, path, body) {
    const r = await fetch(`https://discord.com/api/v10/${path}`, {
      method, headers: { Authorization: `Bot ${this.env.DISCORD_BOT_TOKEN}`, "Content-Type": "application/json" },
      body: body ? JSON.stringify(body) : undefined, signal: AbortSignal.timeout(10_000),
    });
    if (!r.ok) throw new Error(`Discord said ${r.status}`);
    return r.status === 204 ? null : r.json();
  }

  // Replace the assistant's "Looking that up..." line (posted through the "Invicta Voices" webhook) with the
  // apology. If it was Avalon (no line) or the line can't be found, reply to the message instead.
  async giveUp(j) {
    const after = await this.discord("GET", `channels/${j.channel_id}/messages?after=${j.message_id}&limit=20`).catch(() => []);
    const draft = (after || []).find((x) => x.webhook_id && /^\*Looking that up\.\.\.\*$/.test(String(x.content || "").trim()));
    if (draft) {
      const channel = await this.discord("GET", `channels/${j.channel_id}`);
      const inThread = [10, 11, 12].includes(channel.type) && channel.parent_id;
      const hooks = await this.discord("GET", `channels/${inThread ? channel.parent_id : channel.id}/webhooks`);
      const hook = (hooks || []).find((h) => h.id === draft.webhook_id && h.token);
      if (hook) {
        const r = await fetch(`https://discord.com/api/v10/webhooks/${hook.id}/${hook.token}/messages/${draft.id}${inThread ? `?thread_id=${channel.id}` : ""}`, {
          method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ content: STOPPED, allowed_mentions: { parse: [] } }),
        });
        if (r.ok) return;
      }
    } else if ((after || []).some((x) => x.message_reference?.message_id === j.message_id && (x.author?.bot || x.webhook_id))) {
      return;  // it did answer after all
    }
    await this.discord("POST", `channels/${j.channel_id}/messages`, {
      content: STOPPED, allowed_mentions: { parse: [] }, message_reference: { message_id: j.message_id, fail_if_not_exists: false },
    });
  }
}
