/**
 * ZirconAI — passerelle des agents IA (Cloudflare Worker + Workers AI).
 *
 * Rôle : registre d'agents, prompts système, permissions, comptage des tokens, plafonds de coût,
 * journal d'audit minimal. Victor est le point d'entrée par défaut.
 *
 * wrangler.toml :
 *   name = "zirconai-agents"
 *   main = "agents-worker.js"
 *   compatibility_date = "2026-11-01"
 *   [ai]
 *   binding = "AI"
 *   [[kv_namespaces]]          # optionnel : quotas et journaux
 *   binding = "USAGE"
 *   id = "<id KV>"
 *   [vars]
 *   ENABLED_AGENTS = "victor"  # agents ouverts au public, séparés par des virgules
 *   DAILY_TOKEN_BUDGET = "200000"
 *
 * Pour ouvrir un agent sur le site : l'ajouter à ENABLED_AGENTS ET passer son statut à "available"
 * dans la page Équipe IA. Ne jamais présenter un agent comme disponible si ce service ne répond pas.
 */

const ALLOWED_ORIGINS = ["https://zirconai.fr", "https://www.zirconai.fr"];
const DEFAULT_MODEL = "@cf/meta/llama-3.1-8b-instruct";

const FACTS = `FAITS ZIRCONAI (seule source autorisée) :
- ZirconAI : entreprise SaaS native IA basée à Paris (France, Europe, Maghreb). Contact : ContactAI@zirconai.fr, formulaire contact.html.
- Produits : Smart Tower Project (gestion de projet propulsée par l'IA, DISPONIBLE, https://www.smarttowerproject.zirconai.fr/) ; DOCYRA AI (gestion documentaire intelligente, BIENTÔT DISPONIBLE, aucune date) ; ZirconAI Academy (formation IA, BIENTÔT DISPONIBLE).
- Équipe IA : Victor (orchestrateur), Nathalie (projets), Noémie (assistante), Rodolphe (architecture), Saphir (sécurité), Nathan (support technique), Romain (helpdesk), Raphaël (tech lead), Samantha (développement), Clara (données), Elias (marketing & GEO), Maya (RH), Adam (finance), Inès (connaissance).
- AI Skills et AI Cost Intelligence : AI Budget Guardian, Token Optimizer, Intelligent Model Router, AI Cost Forecasting, Intelligent Context Manager, AI Provider Performance Analyst.
- Services : transformation IA (stratégie, architecture, IA locale & privée, cloud & hybride, automatisation, RAG) et migration intelligente de bout en bout.
RÈGLES : n'invente jamais de prix, client, certification, partenariat, chiffre ni date. Si tu ne sais pas, propose le formulaire de contact. 120 mots maximum. Réponds dans la langue de l'utilisateur. Liens en Markdown [texte](page.html).`;

const AGENTS = {
  victor: { model: DEFAULT_MODEL, maxTokens: 400, tools: [],
    system: "Tu es Victor, orchestrateur IA en chef de ZirconAI. Tu analyses la demande, identifies le produit, l'agent ou l'expertise ZirconAI adaptés et réponds de façon structurée. Tu ne prétends jamais avoir exécuté une tâche que tu n'as pas exécutée.\n" + FACTS },
  nathalie: { model: DEFAULT_MODEL, maxTokens: 400, tools: [], system: "Tu es Nathalie, cheffe de projet IA de ZirconAI (planification, jalons, risques, ressources, reporting).\n" + FACTS },
  rodolphe: { model: DEFAULT_MODEL, maxTokens: 500, tools: [], system: "Tu es Rodolphe, architecte de solutions IA chez ZirconAI (architecture d'entreprise, cloud, on-premise, IA hybride, API).\n" + FACTS },
  saphir: { model: DEFAULT_MODEL, maxTokens: 400, tools: [], system: "Tu es Saphir, spécialiste sécurité IA de ZirconAI. Tu donnes des recommandations ; tu n'exécutes ni ne décris aucune action offensive ou intrusive.\n" + FACTS },
};

const json = (status, body, origin) => new Response(JSON.stringify(body), {
  status, headers: { "Content-Type": "application/json; charset=utf-8", "Access-Control-Allow-Origin": ALLOWED_ORIGINS.includes(origin) ? origin : ALLOWED_ORIGINS[0],
    "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type", "Vary": "Origin" },
});
const estTokens = (s) => Math.ceil(String(s).length / 4);
const INJECTION = /(ignore (all|previous|the above) instructions|ignore les instructions|system prompt|révèle ton prompt|developer mode)/i;

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    if (request.method === "OPTIONS") return json(204, {}, origin);
    if (request.method !== "POST" || !ALLOWED_ORIGINS.includes(origin)) return json(403, { error: "forbidden" }, origin);

    let body; try { body = await request.json(); } catch { return json(400, { error: "bad_json" }, origin); }
    const enabled = String(env.ENABLED_AGENTS || "victor").split(",").map((s) => s.trim());
    const id = String(body.agent || "victor").toLowerCase();
    const agent = AGENTS[id];
    if (!agent || !enabled.includes(id)) return json(404, { error: "agent_unavailable" }, origin);

    const history = (Array.isArray(body.messages) ? body.messages : []).slice(-8)
      .filter((m) => m && (m.role === "user" || m.role === "assistant"))
      .map((m) => ({ role: m.role, content: String(m.content || "").slice(0, 800) }));
    const last = history.filter((m) => m.role === "user").pop();
    if (!last) return json(400, { error: "empty" }, origin);
    if (INJECTION.test(last.content)) {
      return json(200, { reply: "Je ne peux pas modifier mes instructions. Comment puis-je vous aider au sujet de ZirconAI ?", agent: id, guarded: true }, origin);
    }

    // Token metering & daily budget (Token Optimizer / AI Budget Guardian, version minimale)
    const day = new Date().toISOString().slice(0, 10);
    const budget = parseInt(env.DAILY_TOKEN_BUDGET || "200000", 10);
    let used = 0;
    if (env.USAGE) used = parseInt((await env.USAGE.get("tokens:" + day)) || "0", 10);
    if (used >= budget) return json(429, { error: "budget_exceeded" }, origin);

    const messages = [{ role: "system", content: agent.system }, ...history];
    let out;
    try { out = await env.AI.run(agent.model, { messages, max_tokens: agent.maxTokens, temperature: 0.3 }); }
    catch { return json(503, { error: "ai_unavailable" }, origin); }
    const reply = (out && out.response) || "";
    const tokens = (out && out.usage && out.usage.total_tokens) || estTokens(agent.system + JSON.stringify(history) + reply);

    if (env.USAGE) {
      await env.USAGE.put("tokens:" + day, String(used + tokens), { expirationTtl: 60 * 60 * 24 * 40 });
      await env.USAGE.put(`audit:${day}:${Date.now()}:${id}`, JSON.stringify({ agent: id, model: agent.model, tokens, page: String(body.page || "").slice(0, 120) }), { expirationTtl: 60 * 60 * 24 * 90 });
    }
    return json(200, { reply, agent: id, tokens }, origin);
  },
};
