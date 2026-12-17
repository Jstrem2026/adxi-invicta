// TRUSTED_HELPERS secret: "Name:key,Name2:key2". Returns the helper's name for a matching key.
export async function trustedHelper(env, key) {
  if (!key) return null;
  const enc = new TextEncoder();
  const want = new Uint8Array(await crypto.subtle.digest("SHA-256", enc.encode(key)));
  // The owner's review key (ADMIN_KEY) also counts: Jordan's own changes go live at once.
  if (env.ADMIN_KEY) {
    const own = new Uint8Array(await crypto.subtle.digest("SHA-256", enc.encode(env.ADMIN_KEY)));
    let d = 0;
    for (let j = 0; j < own.length; j++) d |= own[j] ^ want[j];
    if (d === 0) return "Jordan";
  }
  if (!env.TRUSTED_HELPERS) return null;
  for (const pair of String(env.TRUSTED_HELPERS).split(",")) {
    const i = pair.indexOf(":");
    if (i < 1) continue;
    const who = pair.slice(0, i).trim(), k = pair.slice(i + 1).trim();
    if (!k) continue;
    const have = new Uint8Array(await crypto.subtle.digest("SHA-256", enc.encode(k)));
    let diff = 0;
    for (let j = 0; j < have.length; j++) diff |= have[j] ^ want[j];
    if (diff === 0) return who.slice(0, 60);
  }
  return null;
}


// Checks both headers the site sends: X-Helper-Key (a helper's key) and X-Admin-Key (Jordan's review key),
// then the "remember me" cookie, so a password typed once keeps working on that device.
export async function trustedFrom(env, request) {
  return (await trustedHelper(env, request.headers.get("X-Helper-Key") || "")) ||
    (await trustedHelper(env, request.headers.get("X-Admin-Key") || "")) ||
    (await trustedFromCookie(env, request));
}

// ---------- Remember the password on this device (Jordan, 15 Dec 2026) ----------
// Once Jordan or Kylee enters their password, the server sets a cookie that lasts 400 days (the most
// browsers allow) and is renewed on every visit. It is set by the server and is HttpOnly, so Safari on
// an iPad does not wipe it after 7 days the way it wipes saved page data. It never holds the password:
// only the name and a signature made from that person's password, so changing a password in Cloudflare
// signs that person out everywhere.
export const DOOR_COOKIE = "adxi_door";
const DOOR_MAX_AGE = 400 * 24 * 3600;

function keyFor(env, name) {
  if (name === "Jordan" && env.ADMIN_KEY) return String(env.ADMIN_KEY);
  for (const pair of String(env.TRUSTED_HELPERS || "").split(",")) {
    const i = pair.indexOf(":");
    if (i < 1) continue;
    if (pair.slice(0, i).trim().slice(0, 60) === name) return pair.slice(i + 1).trim() || null;
  }
  return null;
}

async function doorSig(key, name) {
  const enc = new TextEncoder();
  const k = await crypto.subtle.importKey("raw", enc.encode(key), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = new Uint8Array(await crypto.subtle.sign("HMAC", k, enc.encode("adxi-door-v1|" + name)));
  return btoa(String.fromCharCode(...sig)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function readCookie(request, name) {
  for (const part of (request.headers.get("Cookie") || "").split(";")) {
    const i = part.indexOf("=");
    if (i > 0 && part.slice(0, i).trim() === name) return part.slice(i + 1).trim();
  }
  return "";
}

export async function trustedFromCookie(env, request) {
  const raw = readCookie(request, DOOR_COOKIE);
  const dot = raw.lastIndexOf(".");
  if (dot < 1) return null;
  let name;
  try { name = decodeURIComponent(raw.slice(0, dot)); } catch (e) { return null; }
  const key = keyFor(env, name);
  if (!key) return null;
  const want = await doorSig(key, name), have = raw.slice(dot + 1);
  if (want.length !== have.length) return null;
  let d = 0;
  for (let j = 0; j < want.length; j++) d |= want.charCodeAt(j) ^ have.charCodeAt(j);
  return d === 0 ? name : null;
}

// The Set-Cookie header that remembers this person on this device (null if they have no key set up).
export async function doorCookie(env, name) {
  const key = keyFor(env, name);
  if (!key) return null;
  return `${DOOR_COOKIE}=${encodeURIComponent(name)}.${await doorSig(key, name)}; Max-Age=${DOOR_MAX_AGE}; Path=/; Secure; HttpOnly; SameSite=Strict`;
}

// The Set-Cookie header that forgets this device.
export function forgetCookie() {
  return `${DOOR_COOKIE}=; Max-Age=0; Path=/; Secure; HttpOnly; SameSite=Strict`;
}
