/**
 * Logique commune du formulaire de contact (Netlify Functions et Cloudflare Pages Functions).
 * Validation serveur, honeypot, Turnstile optionnel, limitation de débit, envoi via Resend.
 */
const INTERESTS = ["Smart Tower", "GrowthAI", "ZirconAI Migration", "SaaS Control Tower", "DOCYRA AI", "ZirconAI Academy", "AI Transformation", "AI Architecture", "Local & Private AI", "Cloud & Hybrid AI",
  "Intelligent Migration", "AI Skills Engineering", "AI Cost Optimization", "Token Optimization", "AI Agents", "Multi-Model Orchestration", "Partnerships", "Other"];
const LIMITS = { name: 120, company: 160, email: 254, phone: 40, country: 80, subject: 160, message: 5000 };
const EMAIL_RE = /^[^\s@<>"']+@[^\s@<>"']+\.[a-z]{2,}$/i;
const memory = new Map(); // fallback rate limit (per warm instance only)

const json = (status, body, origin) => new Response(JSON.stringify(body), {
  status,
  headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", ...(origin ? { "Access-Control-Allow-Origin": origin, "Vary": "Origin" } : {}) },
});
const clean = (v, max) => String(v == null ? "" : v).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, "").trim().slice(0, max);
const esc = (s) => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

async function memoryHit(key, max, ttl) {
  const now = Date.now();
  const arr = (memory.get(key) || []).filter((t) => now - t < ttl * 1000);
  arr.push(now); memory.set(key, arr);
  return arr.length <= max;
}

export async function handleContact(request, env, ip, limiter) {
  const allowed = (env("ALLOWED_ORIGINS") || "https://zirconai.fr,https://www.zirconai.fr").split(",").map((s) => s.trim());
  const origin = request.headers.get("Origin") || "";
  if (origin && !allowed.includes(origin)) return json(403, { ok: false, error: "forbidden_origin" });
  if (!(request.headers.get("Content-Type") || "").includes("application/json")) return json(415, { ok: false, error: "unsupported" }, origin);

  let data;
  try {
    const raw = await request.text();
    if (raw.length > 20000) return json(413, { ok: false, error: "too_large" }, origin);
    data = JSON.parse(raw);
  } catch { return json(400, { ok: false, error: "bad_json" }, origin); }

  // Honeypot: bots fill the hidden "website" field. Pretend success.
  if (data.website) return json(200, { ok: true }, origin);

  const ipKey = "rl:" + (ip || "unknown");
  const okRate = limiter ? await limiter.hit(ipKey, 5, 600) : await memoryHit(ipKey, 5, 600);
  if (!okRate) return json(429, { ok: false, error: "rate_limited" }, origin);

  const f = {};
  for (const k of Object.keys(LIMITS)) f[k] = clean(data[k], LIMITS[k]);
  f.interest = INTERESTS.includes(data.interest) ? data.interest : "";
  const errors = [];
  for (const k of ["name", "company", "email", "country", "subject", "message"]) if (!f[k]) errors.push(k);
  if (f.email && !EMAIL_RE.test(f.email)) errors.push("email");
  if (!f.interest) errors.push("interest");
  if (f.message && f.message.length < 20) errors.push("message");
  if (data.consent !== true) errors.push("consent");
  if (errors.length) return json(422, { ok: false, error: "validation", fields: [...new Set(errors)] }, origin);

  const tsSecret = env("TURNSTILE_SECRET");
  if (tsSecret) {
    const token = clean(data["cf-turnstile-response"], 2048);
    const r = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
      method: "POST", body: new URLSearchParams({ secret: tsSecret, response: token, remoteip: ip || "" }),
    }).then((x) => x.json()).catch(() => ({ success: false }));
    if (!r.success) return json(403, { ok: false, error: "captcha" }, origin);
  }

  const key = env("RESEND_API_KEY");
  const to = env("CONTACT_TO") || "ContactAI@zirconai.fr";
  const from = env("CONTACT_FROM") || "ZirconAI <noreply@zirconai.fr>";
  if (!key) return json(500, { ok: false, error: "not_configured" }, origin);

  const rows = [["Nom", f.name], ["Entreprise", f.company], ["E-mail", f.email], ["Téléphone", f.phone || "—"], ["Pays", f.country],
    ["Domaine d'intérêt", f.interest], ["Sujet", f.subject], ["Consentement RGPD", "Oui — " + new Date().toISOString()], ["Page", clean(data.page, 200)], ["Langue", clean(data.lang, 5)]];
  const html = `<h2>Nouvelle demande — ${esc(f.interest)}</h2><table cellpadding="6" style="border-collapse:collapse">${rows.map(([a, b]) => `<tr><td style="color:#666">${esc(a)}</td><td><b>${esc(b)}</b></td></tr>`).join("")}</table><h3>Message</h3><p style="white-space:pre-wrap">${esc(f.message)}</p>`;
  const text = rows.map(([a, b]) => `${a}: ${b}`).join("\n") + "\n\nMessage:\n" + f.message;

  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({ from, to: [to], reply_to: f.email, subject: `[ZirconAI] ${f.interest} — ${f.subject}`.slice(0, 200), html, text }),
  }).catch(() => null);
  if (!res || !res.ok) return json(502, { ok: false, error: "send_failed" }, origin);
  return json(200, { ok: true }, origin);
}
