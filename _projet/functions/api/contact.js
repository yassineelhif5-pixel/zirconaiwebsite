/**
 * Cloudflare Pages Function — POST /api/contact
 * Envoie la demande à ContactAI@zirconai.fr via l'API Resend (aucun secret côté navigateur).
 *
 * Variables d'environnement (Pages > Settings > Environment variables) :
 *   RESEND_API_KEY      (secret)  clé API Resend
 *   CONTACT_TO          ContactAI@zirconai.fr
 *   CONTACT_FROM        ex. "ZirconAI <noreply@zirconai.fr>" (domaine vérifié dans Resend)
 *   TURNSTILE_SECRET    (optionnel, secret) active la vérification anti-bot Cloudflare Turnstile
 *   ALLOWED_ORIGINS     (optionnel) "https://zirconai.fr,https://www.zirconai.fr"
 * Liaison KV optionnelle : RATE_LIMIT (limite à 5 envois / 10 min / IP).
 */
import { handleContact } from "../../netlify/lib/contact-core.mjs";

export async function onRequestPost({ request, env }) {
  const ip = request.headers.get("CF-Connecting-IP") || "";
  const kv = env.RATE_LIMIT;
  const limiter = kv ? {
    async hit(key, max, ttl) {
      const n = parseInt((await kv.get(key)) || "0", 10) + 1;
      await kv.put(key, String(n), { expirationTtl: ttl });
      return n <= max;
    }
  } : null;
  return handleContact(request, (k) => env[k], ip, limiter);
}

export async function onRequest() {
  return new Response(JSON.stringify({ ok: false, error: "method_not_allowed" }), { status: 405, headers: { "Content-Type": "application/json" } });
}
