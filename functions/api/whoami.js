// ADXI: Invicta: is this browser recognised as Jordan or a trusted helper?
//   GET    /api/whoami   who this browser is. When it is recognised, the "remember me" cookie is set or renewed,
//                        so the password never has to be typed again on this device.
//   DELETE /api/whoami   forget this device (the Name / password box saved with an empty password, or Sign out).
import { trustedFrom, doorCookie, forgetCookie } from "../_lib/trusted.js";

export async function onRequestGet({ request, env }) {
  const name = await trustedFrom(env, request);
  const headers = new Headers({ "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" });
  if (name) {
    const c = await doorCookie(env, name);
    if (c) headers.append("Set-Cookie", c);
  }
  return new Response(JSON.stringify({ name: name || null }), { headers });
}

export async function onRequestDelete() {
  return new Response(JSON.stringify({ name: null }), {
    headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", "Set-Cookie": forgetCookie() },
  });
}
