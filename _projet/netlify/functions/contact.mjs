/**
 * Netlify Function — POST /api/contact
 * Variables d'environnement Netlify : RESEND_API_KEY, CONTACT_TO, CONTACT_FROM, (optionnel) TURNSTILE_SECRET, ALLOWED_ORIGINS.
 */
import { handleContact } from "../lib/contact-core.mjs";

export default async (request, context) => {
  if (request.method !== "POST") {
    return new Response(JSON.stringify({ ok: false, error: "method_not_allowed" }), { status: 405, headers: { "Content-Type": "application/json" } });
  }
  const env = (k) => (globalThis.Netlify && Netlify.env.get(k)) || process.env[k];
  return handleContact(request, env, context.ip || "", null);
};

export const config = { path: "/api/contact" };
