/*!
 * Victor — assistant d'accueil ZirconAI (widget de discussion pour tout le site).
 *
 * Fonctionne gratuitement, sans serveur : il répond à partir d'une base de
 * connaissances intégrée (services, SaaS, tarifs, blog, contact).
 *
 * Option IA générative (gratuite avec Cloudflare Workers AI) :
 *   1. déployez worker/assistant-worker.js (voir ASSISTANT-IA.md) ;
 *   2. renseignez son URL dans ENDPOINT ci-dessous ;
 *   3. ajoutez cette URL à connect-src dans _headers et dans la balise CSP des pages.
 * En cas d'erreur ou de quota atteint, le widget revient automatiquement
 * à la base de connaissances locale.
 */
(function () {
  "use strict";
  if (window.__zcAssistant) return;
  window.__zcAssistant = true;

  var ENDPOINT = ""; // ex. "https://zirconai-assistant.<compte>.workers.dev/chat"
  var MAIL = "ContactAI@zirconai.fr";
  var BLOG = "https://infosetarchitectureszirocanai.blogspot.com/";
  var TOWER = "https://www.smarttowerproject.zirconai.fr/";
  var GROWTH = "https://growthai.zirconai.fr/";

  /* ------------------------------------------------------------------ */
  /* Base de connaissances : mots-clés (sans accents) -> réponse FR/EN   */
  /* ------------------------------------------------------------------ */
  var KB = [
    { id: "hello", k: ["bonjour", "salut", "hello", "hi", "bonsoir", "coucou", "hey"], w: 1,
      fr: "Bonjour, je suis <b>Victor</b>, l'orchestrateur IA de ZirconAI. Je peux vous présenter nos <b>produits</b> (Smart Tower, Filewit AI, ZirconAI Academy), notre <b>équipe d'agents IA</b>, les <b>AI Skills</b>, la <b>maîtrise des coûts IA</b> ou vous orienter vers un architecte. Que cherchez-vous ?",
      en: "Hello, I'm <b>Victor</b>, ZirconAI's AI orchestrator. I can introduce our <b>products</b> (Smart Tower, Filewit AI, ZirconAI Academy), our <b>AI agent team</b>, <b>AI Skills</b>, <b>AI cost control</b>, or connect you with an architect. What are you looking for?" },
    { id: "about", k: ["zirconai", "qui etes", "qui est", "entreprise", "societe", "about", "who are", "presentation", "startup", "agence"], w: 1,
      fr: "ZirconAI est une <b>entreprise technologique de l'IA</b> basée à Paris. Nous couvrons tout ce qui entoure l'intelligence artificielle : stratégie et architecture IA, agents IA, AI Skills, IA locale et cloud, automatisation, intégration, migration, sécurité, maîtrise des coûts et formation — et nous éditons nos propres SaaS (Smart Tower, GrowthAI…). Nous intervenons en France, en Europe et au Maghreb. <a href=\"apropos.html\">En savoir plus</a>",
      en: "ZirconAI is a Paris-based <b>AI technology company</b>. We cover everything around AI: strategy and architecture, AI agents, AI Skills, local and cloud AI, automation, integration, migration, security, cost control and training — and we publish our own SaaS products (Smart Tower, GrowthAI…). <a href=\"en.html\">Learn more</a>" },
    { id: "products", k: ["saas", "logiciel", "solution", "solutions", "produit", "produits", "application", "catalogue", "software", "product", "products"], w: 1,
      fr: "Notre catalogue compte 6 produits :<ul><li><a href=\"smart-tower.html\">Smart Tower Project</a> — gestion de projet propulsée par l'IA (<b>disponible, essai gratuit</b>)</li><li><a href=\"growthai.html\">GrowthAI</a> — SEO, GEO et campagnes de prospection (<b>disponible</b>)</li><li><a href=\"zirconai-migration.html\">ZirconAI Migration</a> — migration de données et documents avec suivi en temps réel (<b>disponible le 3 janvier 2027</b>)</li><li><a href=\"saas-control-tower.html\">Intelligence SaaS Control Tower</a> — pilotage des IA de développement sur des SaaS existants (<b>bêta, publication le 3 janvier 2027</b>)</li><li><a href=\"doctasens-ai.html\">Filewit AI</a> — gestion documentaire intelligente (<b>bientôt disponible</b>)</li><li><a href=\"zirconai-academy.html\">ZirconAI Academy</a> — formation à l'IA (<b>bientôt disponible</b>)</li></ul>",
      en: "Our catalogue has 6 products:<ul><li><a href=\"en-smart-tower.html\">Smart Tower Project</a> — AI-powered project management (<b>available, free trial</b>)</li><li><a href=\"en-growthai.html\">GrowthAI</a> — SEO, GEO and prospecting campaigns (<b>available</b>)</li><li><a href=\"en-zirconai-migration.html\">ZirconAI Migration</a> — data and document migration with real-time tracking (<b>available on 3 January 2027</b>)</li><li><a href=\"en-saas-control-tower.html\">Intelligence SaaS Control Tower</a> — AI control for developing existing SaaS (<b>beta, launching 3 January 2027</b>)</li><li><a href=\"en-doctasens-ai.html\">Filewit AI</a> — intelligent document management (<b>coming soon</b>)</li><li><a href=\"en-zirconai-academy.html\">ZirconAI Academy</a> — AI learning (<b>coming soon</b>)</li></ul>" },
    { id: "tower", n: ["smart tower", "smarttower", "tower"], k: ["projet", "projets", "gestion de projet", "pmo", "planning", "jalons", "portefeuille", "tests", "qa", "temps", "ressources", "project", "portfolio"], w: 1.1,
      fr: "<b>Smart Tower Project</b> gère le cycle de vie complet de vos projets grâce à la collaboration humain-IA : planification, tâches, ressources, portefeuille, agents IA, orchestration multi-agent, risques, jalons, suivi du temps, tests et QA, reporting et intégrations API. ZirconAI vous offre un <b>essai gratuit</b> : <a href=\"" + TOWER + "\" target=\"_blank\" rel=\"noopener\">essayer Smart Tower</a> · <a href=\"smart-tower.html\">en savoir plus</a>",
      en: "<b>Smart Tower Project</b> manages the full project lifecycle through human-AI collaboration: planning, tasks, resources, portfolio, AI agents, multi-agent orchestration, risks, milestones, time tracking, test and QA, reporting and API integrations. ZirconAI offers a <b>free trial</b>: <a href=\"" + TOWER + "\" target=\"_blank\" rel=\"noopener\">try Smart Tower</a> · <a href=\"en-smart-tower.html\">learn more</a>" },
    { id: "growth", n: ["growthai", "growth ia", "growth"], k: ["seo", "geo", "referencement", "visibilite", "prospection", "prospecter", "campagne", "campagnes", "leads", "marketing", "chatgpt", "perplexity", "prospecting", "ranking"], w: 1.25,
      fr: "<b>GrowthAI</b> est notre SaaS de croissance : il gère votre <b>SEO</b>, votre <b>GEO</b> (visibilité dans les moteurs de réponse IA comme ChatGPT, Perplexity ou Gemini) et vos <b>campagnes de prospection</b>. <a href=\"" + GROWTH + "\" target=\"_blank\" rel=\"noopener\">Accéder à GrowthAI</a> · <a href=\"growthai.html\">en savoir plus</a>",
      en: "<b>GrowthAI</b> is our growth SaaS: it manages your <b>SEO</b>, your <b>GEO</b> (visibility in AI answer engines such as ChatGPT, Perplexity or Gemini) and your <b>prospecting campaigns</b>. <a href=\"" + GROWTH + "\" target=\"_blank\" rel=\"noopener\">Open GrowthAI</a> · <a href=\"en-growthai.html\">learn more</a>" },
    { id: "control", n: ["control tower", "saas control"], k: ["amoa", "evolution", "evolutions", "demande d evolution", "developpeur", "developpeurs", "tech lead", "maintenance", "saas existant", "change request", "developers"], w: 1.2,
      fr: "<b>Intelligence SaaS Control Tower</b> contrôle les IA qui développent directement sur vos SaaS existants : la demande d'évolution arrive, je l'analyse, mon assistant AMOA la compare à l'existant et gère les évolutions, je contacte directement les développeurs et le tech lead, et le chef de projet assistant IA assure le suivi. Le produit est <b>en bêta, publication le 3 janvier 2027</b>. <a href=\"saas-control-tower.html\">En savoir plus</a> · <a href=\"contact.html?interet=SaaS%20Control%20Tower\">Rejoindre la bêta</a>",
      en: "<b>Intelligence SaaS Control Tower</b> controls the AIs that develop directly on your existing SaaS: the change request arrives, I analyse it, my AMOA assistant compares it with the existing product and manages the changes, I contact the developers and the tech lead directly, and the AI project manager assistant tracks progress. <b>Beta, launching 3 January 2027</b>. <a href=\"en-saas-control-tower.html\">Learn more</a>" },
    { id: "docyra", n: ["docyra"], k: ["document", "documents", "ged", "ecm", "ocr", "archivage", "contrat", "contrats", "facture", "factures", "sharepoint", "docwise"], w: 1.2,
      fr: "<b>Filewit AI</b> est notre future plateforme de gestion documentaire intelligente (ECM, OCR, classification, recherche sémantique, RAG, workflows, intégrations Microsoft 365). Elle est <b>bientôt disponible</b> : aucune date n'est encore annoncée. <a href=\"doctasens-ai.html\">Découvrir Filewit AI</a> · <a href=\"contact.html?interet=Filewit%20AI\">Rejoindre la liste d'attente</a>",
      en: "<b>Filewit AI</b> is our upcoming intelligent document management platform (ECM, OCR, classification, semantic search, RAG, workflows, Microsoft 365 integrations). It is <b>coming soon</b>, with no launch date announced yet. <a href=\"en-doctasens-ai.html\">Discover Filewit AI</a> · <a href=\"en-contact.html?interest=Filewit%20AI\">Join the waiting list</a>" },
    { id: "academy", n: ["academy", "academie"], k: ["formation", "former", "apprendre", "cours", "certification", "training", "learn", "learning"], w: 1.2,
      fr: "<b>ZirconAI Academy</b> sera notre plateforme de formation professionnelle à l'IA : parcours personnalisés, laboratoires pratiques, évaluations, suivi des compétences (IA générative, LLM, agents, RAG, prompt engineering, architecture IA…). Elle est <b>bientôt disponible</b>. <a href=\"zirconai-academy.html\">En savoir plus</a>",
      en: "<b>ZirconAI Academy</b> will be our professional AI learning platform: personalised paths, practical labs, assessments and skills tracking. It is <b>coming soon</b>. <a href=\"en-zirconai-academy.html\">Learn more</a>" },
    { id: "team", k: ["agent", "agents", "equipe", "nathalie", "noemie", "rodolphe", "saphir", "nathan", "romain", "raphael", "samantha", "clara", "elias", "maya", "adam", "ines", "team", "multi agent", "orchestration", "orchestrateur"], w: 1.1,
      fr: "Je coordonne une équipe de <b>14 agents IA spécialisés</b> : Nathalie (projets), Noémie (assistante de direction), Rodolphe (architecture), Saphir (sécurité), Nathan (support technique), Romain (helpdesk), Raphaël (tech lead), Samantha (développement), Clara, Elias, Maya, Adam et Inès. Leurs conversations directes sur le site ouvriront dès que leurs services seront connectés. <a href=\"ai-team.html\">Rencontrer l'équipe IA</a>",
      en: "I coordinate a team of <b>14 specialised AI agents</b>: Nathalie (projects), Noémie (executive assistant), Rodolphe (architecture), Saphir (security), Nathan (tech support), Romain (helpdesk), Raphaël (tech lead), Samantha (development), Clara, Elias, Maya, Adam and Inès. Their direct chats on the site will open once their services are connected. <a href=\"en-ai-team.html\">Meet the AI team</a>" },
    { id: "skills", k: ["skill", "skills", "competence", "competences", "capacite"], w: 1.2,
      fr: "Les <b>AI Skills</b> donnent aux modèles des méthodes, des connaissances et des outils pour une tâche professionnelle précise. ZirconAI les conçoit, les intègre, les évalue, les versionne et les maintient. <a href=\"ai-skills.html#galerie\">Voir la galerie de Skills</a>",
      en: "<b>AI Skills</b> give models methods, knowledge and tools for a specific professional task. ZirconAI designs, integrates, evaluates, versions and maintains them. <a href=\"ai-skills.html#galerie\">See the Skills gallery</a>" },
    { id: "cost", n: ["token", "tokens"], k: ["cout", "couts", "budget", "budgets", "depense", "depenses", "facture ia", "prix", "tarif", "tarifs", "optimisation", "routage", "router", "cost", "costs", "pricing", "price", "spend"], w: 1.2,
      fr: "Avec <b>AI Cost Intelligence</b>, nous aidons à maîtriser les coûts de l'IA : AI Budget Guardian, Token Optimizer, Intelligent Model Router, AI Cost Forecasting, Intelligent Context Manager et AI Provider Performance Analyst. <a href=\"ai-cost-intelligence.html\">Optimiser vos coûts IA</a>. Pour un devis sur nos offres, <a href=\"contact.html\">contactez-nous</a>.",
      en: "With <b>AI Cost Intelligence</b>, we help control AI costs: AI Budget Guardian, Token Optimizer, Intelligent Model Router, AI Cost Forecasting, Intelligent Context Manager and AI Provider Performance Analyst. <a href=\"en-ai-cost-intelligence.html\">Optimize your AI costs</a>. For pricing, <a href=\"en-contact.html\">contact us</a>." },
    { id: "transfo", k: ["transformation", "strategie", "architecture", "maturite", "cas d usage", "feuille de route", "rag", "automatisation", "automatiser", "strategy", "automation"], w: 1,
      fr: "Nous accompagnons la <b>transformation IA</b> : stratégie IA, architecture IA d'entreprise et multi-agent, IA locale et privée, cloud et IA hybride, automatisation intelligente et RAG d'entreprise. <a href=\"transformation-ia.html\">Découvrir la transformation IA</a>",
      en: "We support <b>AI transformation</b>: AI strategy, enterprise and multi-agent architecture, local and private AI, cloud and hybrid AI, intelligent automation and enterprise RAG. <a href=\"transformation-ia.html\">Discover AI transformation (FR)</a>" },
    { id: "local", k: ["local", "locale", "prive", "privee", "on premise", "souverainete", "llm local", "gpu", "cloud", "azure", "aws", "hybride", "hybrid"], w: 1.1,
      fr: "Pour l'<b>IA locale et privée</b> (LLM on-premise, souveraineté des données, inférence privée) ou l'<b>IA hybride</b> (Azure, AWS, Google Cloud, routage entre modèles locaux et cloud), voyez <a href=\"transformation-ia.html#ia-locale\">IA locale &amp; privée</a> et <a href=\"transformation-ia.html#cloud\">Cloud &amp; IA hybride</a>.",
      en: "For <b>local and private AI</b> (on-premise LLMs, data sovereignty, private inference) or <b>hybrid AI</b> (Azure, AWS, Google Cloud, routing between local and cloud models), see <a href=\"transformation-ia.html#ia-locale\">Local &amp; private AI (FR)</a>." },
    { id: "migration", n: ["zirconai migration"], k: ["migration", "migrer", "moderniser", "modernisation", "legacy", "existant", "transfert", "transferer", "donnees", "documents", "migrate"], w: 1.2,
      fr: "Pour vos migrations, deux options :<ul><li><a href=\"zirconai-migration.html\">ZirconAI Migration</a>, notre SaaS qui lance et suit en temps réel la migration de vos données et documents, de n'importe quel système vers un SaaS ou un composant cloud, via les API. <b>Disponible le 3 janvier 2027</b>.</li><li>Notre accompagnement de <a href=\"migration-intelligente.html\">migration intelligente</a> de bout en bout (audit, stratégie, migration, intégration de l'IA, tests, exploitation).</li></ul>",
      en: "For migrations, two options:<ul><li><a href=\"en-zirconai-migration.html\">ZirconAI Migration</a>, our SaaS that launches and tracks your data and document migrations in real time, from any system to a SaaS or cloud component, via APIs. <b>Available on 3 January 2027</b>.</li><li>Our end-to-end <a href=\"migration-intelligente.html\">intelligent migration</a> service (FR).</li></ul>" },
    { id: "security", k: ["securite", "cybersecurite", "rgpd", "ai act", "donnees", "confidentialite", "security", "gdpr", "privacy"], w: 1,
      fr: "Sécurité et gouvernance sont intégrées : contrôle d'accès, isolation des clients, protection contre l'injection de prompt, journaux d'audit et validation humaine des actions sensibles. Voir <a href=\"security.html\">Cybersécurité IA</a>.",
      en: "Security and governance are built in: access control, tenant isolation, prompt-injection protection, audit logs and human approval for sensitive actions. See <a href=\"security.html\">AI security (FR)</a>." },
    { id: "cases", k: ["exemple", "exemples", "cas client", "reference", "references", "morgan", "moderna", "siemens", "success", "temoignage"], w: 1.1,
      fr: "Nous publions des <b>analyses indépendantes</b> d'adoptions de l'IA documentées publiquement (Morgan Stanley, Moderna, Siemens) — ces entreprises ne sont pas nos clientes. <a href=\"etudes-de-cas.html\">Lire les études de cas</a>",
      en: "We publish <b>independent analyses</b> of publicly documented AI adoptions (Morgan Stanley, Moderna, Siemens) — these companies are not our clients. <a href=\"etudes-de-cas.html\">Read the case studies (FR)</a>" },
    { id: "tech", k: ["openai", "anthropic", "gemini", "mistral", "llama", "deepseek", "microsoft", "nvidia", "ovh", "salesforce", "sap", "servicenow", "n8n", "zapier", "make", "supabase", "postgresql", "technologie", "technologies"], w: 1,
      fr: "Nous intégrons les principaux écosystèmes : modèles (OpenAI, Anthropic, Gemini, Mistral, Llama…), cloud (Azure, AWS, Google Cloud, OVHcloud), applications (Microsoft 365, Salesforce, SAP, ServiceNow), automatisation et données. <a href=\"technologies.html\">Voir l'écosystème</a>",
      en: "We integrate the main ecosystems: models, cloud, enterprise applications, automation and data. <a href=\"technologies.html\">See the ecosystem (FR)</a>" },
    { id: "architect", k: ["ziricon", "document d architecture", "dat"], w: 1.2,
      fr: "Pour cadrer une mission technique et produire un document d'architecture, essayez <a href=\"ziricon-assistant.html\">Ziricon, notre architecte IA</a>.",
      en: "To scope a technical mission and produce an architecture document, try <a href=\"ziricon-assistant.html\">Ziricon, our AI architect</a>." },
    { id: "blog", k: ["blog", "article", "articles", "actualite", "news"], w: 1.2,
      fr: "Nos analyses sont sur le <a href=\"blog.html\">blog ZirconAI</a>.", en: "Read our insights on the <a href=\"blog.html\">ZirconAI blog</a>." },
    { id: "where", k: ["adresse", "ou etes", "situes", "tunisie", "maghreb", "europe", "paris", "pays", "where"], w: 0.9,
      fr: "ZirconAI est basée à <b>Paris</b> et intervient en France, en Europe et au Maghreb, notamment en Tunisie.",
      en: "ZirconAI is based in <b>Paris</b> and works across France, Europe and the Maghreb (notably Tunisia)." },
    { id: "contact", k: ["contact", "contacter", "rendez vous", "rdv", "appel", "rappeler", "email", "mail", "telephone", "joindre", "humain", "commercial", "devis", "demo", "call", "meeting", "quote"], w: 1.3,
      fr: "Avec plaisir. Utilisez le <a href=\"contact.html\">formulaire de contact</a> ou écrivez à <a href=\"mailto:" + MAIL + "\">" + MAIL + "</a> : un membre de l'équipe vous répondra.",
      en: "Sure. Use the <a href=\"en-contact.html\">contact form</a> or email <a href=\"mailto:" + MAIL + "\">" + MAIL + "</a>: a team member will get back to you." },
    { id: "thanks", k: ["merci", "thanks", "thank", "super", "parfait", "genial", "top"], w: 1,
      fr: "Avec plaisir ! N'hésitez pas si vous avez une autre question.", en: "You're welcome! Ask me anything else." }
  ];

  var QUICK = {
    fr: ["Que fait ZirconAI ?", "Vos produits", "Smart Tower", "GrowthAI", "Équipe IA", "Coûts IA & tokens"],
    en: ["What does ZirconAI do?", "Your products", "Smart Tower", "GrowthAI", "AI team", "AI costs & tokens"]
  };

  /* ------------------------------------------------------------------ */
  function norm(s) {
    return (" " + String(s).toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "")
      .replace(/[^a-z0-9]+/g, " ") + " ");
  }
  function lang() {
    var l = (document.documentElement.lang || "fr").slice(0, 2);
    return l === "en" ? "en" : "fr";
  }
  function detectLang(text) {
    var t = norm(text);
    var en = (t.match(/ (the|what|how|your|you|is|are|do|does|price|pricing|can|who|where|i|my|please) /g) || []).length;
    var fr = (t.match(/ (le|la|les|des|vos|votre|est|quoi|comment|combien|je|un|une|pour|et|qui|ou) /g) || []).length;
    if (en > fr) return "en";
    if (fr > en) return "fr";
    return lang();
  }
  function answer(text) {
    var t = norm(text), best = null, bestScore = 0;
    KB.forEach(function (item) {
      var score = 0;
      item.k.forEach(function (kw) {
        if (t.indexOf(" " + norm(kw).trim() + " ") >= 0) score += kw.indexOf(" ") > 0 ? 2 : 1;
      });
      // A product named explicitly wins over generic intents (e.g. "prix InvoiceFlow")
      if (item.n && item.n.some(function (n) { return t.indexOf(" " + n + " ") >= 0; })) score += 4;
      score *= item.w;
      if (score > bestScore) { bestScore = score; best = item; }
    });
    return bestScore > 0 ? best : null;
  }
  function esc(s) {
    var d = document.createElement("div"); d.textContent = s; return d.innerHTML;
  }
  // Minimal, safe formatting for LLM answers: escape, then links + bold + line breaks.
  function fmt(s) {
    return esc(s)
      .replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
      .replace(/\[([^\]]+)\]\(((?:https?:\/\/|mailto:)[^\s)]+|[a-z0-9-]+\.html(?:#[a-z0-9-]+)?)\)/gi, '<a href="$2">$1</a>')
      .replace(/\n/g, "<br>");
  }

  /* ------------------------------------------------------------------ */
  var css = "" +
    ".zca-launch{position:fixed;right:24px;bottom:24px;z-index:2147480000;display:flex;align-items:center;gap:10px;padding:12px 18px 12px 12px;border:1px solid rgba(231,196,104,.55);border-radius:999px;background:linear-gradient(135deg,#12303d,#0A1620);color:#EDE6D6;font:600 14px 'Space Grotesk',system-ui,sans-serif;box-shadow:0 14px 40px rgba(0,0,0,.45);cursor:pointer;transition:transform .25s,border-color .25s}" +
    ".zca-launch:hover{transform:translateY(-3px);border-color:#E7C468}" +
    ".zca-launch .zca-ico{width:34px;height:34px;border-radius:50%;display:grid;place-items:center;background:#C9A648;color:#0A1620;font-size:17px}" +
    ".zca-launch .zca-live{width:8px;height:8px;border-radius:50%;background:#66e291;box-shadow:0 0 8px #66e291}" +
    ".ui-fab{right:auto!important;left:24px!important}" +
    ".zca-panel{position:fixed;right:24px;bottom:92px;z-index:2147480001;width:min(390px,calc(100vw - 24px));height:min(580px,calc(100vh - 120px));display:none;flex-direction:column;border:1px solid rgba(201,166,72,.45);border-radius:20px;overflow:hidden;background:#0A1620;color:#EDE6D6;font:15px/1.55 'Space Grotesk',system-ui,sans-serif;box-shadow:0 30px 90px rgba(0,0,0,.6)}" +
    ".zca-panel.open{display:flex;animation:zcaIn .25s ease}" +
    "@keyframes zcaIn{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}" +
    ".zca-head{display:flex;align-items:center;gap:12px;padding:14px 16px;background:linear-gradient(135deg,#12303d,#0E212B);border-bottom:1px solid rgba(237,230,214,.1)}" +
    ".zca-head img{width:36px;height:36px;object-fit:contain}" +
    ".zca-head b{display:block;font-family:'Fraunces',Georgia,serif;font-size:16px}" +
    ".zca-head small{color:#3C8C8C;font-size:12px}" +
    ".zca-x{margin-left:auto;background:none;border:1px solid rgba(237,230,214,.2);color:#EDE6D6;width:32px;height:32px;border-radius:50%;cursor:pointer;font-size:15px}" +
    ".zca-x:hover{border-color:#E7C468;color:#E7C468}" +
    ".zca-log{flex:1;overflow-y:auto;padding:16px;display:flex;flex-direction:column;gap:10px}" +
    ".zca-m{max-width:88%;padding:10px 14px;border-radius:14px;word-wrap:break-word}" +
    ".zca-m.bot{align-self:flex-start;background:#122A36;border:1px solid rgba(237,230,214,.08);border-bottom-left-radius:4px}" +
    ".zca-m.me{align-self:flex-end;background:#C9A648;color:#0A1620;border-bottom-right-radius:4px}" +
    ".zca-m a{color:#E7C468;text-decoration:underline}.zca-m.me a{color:#0A1620}" +
    ".zca-m ul{margin:6px 0 0 18px}" +
    ".zca-typing span{display:inline-block;width:6px;height:6px;margin:0 2px;border-radius:50%;background:#C9A648;animation:zcaDot 1s infinite}" +
    ".zca-typing span:nth-child(2){animation-delay:.15s}.zca-typing span:nth-child(3){animation-delay:.3s}" +
    "@keyframes zcaDot{0%,80%,100%{opacity:.3}40%{opacity:1}}" +
    ".zca-quick{display:flex;flex-wrap:wrap;gap:6px;padding:0 16px 10px}" +
    ".zca-quick button{border:1px solid rgba(201,166,72,.45);background:transparent;color:#EDE6D6;border-radius:999px;padding:6px 11px;font:13px 'Space Grotesk',system-ui,sans-serif;cursor:pointer}" +
    ".zca-quick button:hover{background:rgba(201,166,72,.12);color:#E7C468}" +
    ".zca-form{display:flex;gap:8px;padding:12px;border-top:1px solid rgba(237,230,214,.1)}" +
    ".zca-form input{flex:1;min-width:0;background:#0E212B;border:1px solid rgba(237,230,214,.18);border-radius:12px;color:#EDE6D6;padding:11px 13px;font:15px 'Space Grotesk',system-ui,sans-serif;outline:none}" +
    ".zca-form input:focus{border-color:#C9A648}" +
    ".zca-form button{border:0;border-radius:12px;padding:0 16px;background:#C9A648;color:#0A1620;font-weight:700;cursor:pointer}" +
    ".zca-note{padding:0 14px 10px;font-size:11px;color:rgba(237,230,214,.45)}" +
    "@media(max-width:600px){.zca-launch{right:12px;bottom:12px;padding:10px}.zca-launch .zca-txt{display:none}.zca-panel{right:12px;left:12px;width:auto;bottom:76px}.ui-fab{left:12px!important}}";

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }

  function init() {
    var style = el("style"); style.id = "zc-assistant-css"; style.textContent = css;
    document.head.appendChild(style);

    var L = lang();
    var launch = el("button", "zca-launch",
      '<span class="zca-ico" aria-hidden="true">✦</span><span class="zca-txt">' + (L === "en" ? "Talk to Victor" : "Parler à Victor") + '</span><span class="zca-live" aria-hidden="true"></span>');
    launch.type = "button";
    launch.setAttribute("aria-label", L === "en" ? "Talk to Victor, ZirconAI orchestrator" : "Parler à Victor, l'orchestrateur ZirconAI");
    launch.setAttribute("aria-expanded", "false");

    var panel = el("div", "zca-panel");
    panel.setAttribute("role", "dialog");
    panel.setAttribute("aria-label", "Victor — ZirconAI");
    panel.innerHTML =
      '<div class="zca-head"><img src="assets/zirconai-logo-2026.webp" alt="" width="36" height="36"><div><b>Victor · Orchestrateur IA</b><small>● ' +
      (L === "en" ? "Concierge mode — knowledge base answers" : "Mode accueil — réponses de la base de connaissances") +
      '</small></div><button class="zca-x" type="button" aria-label="Fermer">✕</button></div>' +
      '<div class="zca-log" aria-live="polite"></div><div class="zca-quick"></div>' +
      '<form class="zca-form"><input type="text" maxlength="500" autocomplete="off" aria-label="Votre message" placeholder="' +
      (L === "en" ? "Ask your question…" : "Posez votre question…") + '"><button type="submit">' + (L === "en" ? "Send" : "Envoyer") + '</button></form>' +
      '<div class="zca-note">' + (L === "en" ? "Automated assistant. Do not share sensitive data." : "Assistant automatisé. Ne partagez pas de données sensibles.") + '</div>';

    // Assets path for pages in sub-folders (none today, but safe)
    var img = panel.querySelector("img");
    var self = document.querySelector('script[src*="zc-assistant.js"]');
    if (self) img.src = self.getAttribute("src").replace(/zc-assistant\.js.*$/, "zirconai-logo-2026.webp");

    document.body.appendChild(launch);
    document.body.appendChild(panel);

    var log = panel.querySelector(".zca-log");
    var quick = panel.querySelector(".zca-quick");
    var form = panel.querySelector(".zca-form");
    var input = form.querySelector("input");
    var history = [];
    var started = false;

    function add(html, who) {
      var m = el("div", "zca-m " + who, html);
      log.appendChild(m);
      log.scrollTop = log.scrollHeight;
      return m;
    }
    function renderQuick(l) {
      quick.innerHTML = "";
      QUICK[l].forEach(function (q) {
        var b = el("button"); b.type = "button"; b.textContent = q;
        b.addEventListener("click", function () { send(q); });
        quick.appendChild(b);
      });
      var c = el("button"); c.type = "button"; c.textContent = l === "en" ? "Get a call back" : "Être recontacté";
      c.addEventListener("click", callback);
      quick.appendChild(c);
    }
    function callback() {
      var l = lang();
      var q = history.filter(function (h) { return h.role === "user"; }).map(function (h) { return h.content; }).slice(-1)[0] || "";
      add((l === "en" ? "Opening the contact form…" : "J'ouvre le formulaire de contact…"), "bot");
      window.location.href = (l === "en" ? "en-contact.html" : "contact.html");
      return;
      var body = encodeURIComponent((l === "en" ? "Hello,\n\nI'd like to be contacted about: " : "Bonjour,\n\nJe souhaite être recontacté au sujet de : ") +
        (history.filter(function (h) { return h.role === "user"; }).map(function (h) { return h.content; }).slice(-3).join(" / ") || "…"));
      add((l === "en" ? "I'm opening your email app with a pre-filled message to " : "J'ouvre votre messagerie avec un message pré-rempli pour ") +
        '<a href="mailto:' + MAIL + '">' + MAIL + "</a>.", "bot");
      window.location.href = "mailto:" + MAIL + "?subject=" + encodeURIComponent("Demande depuis l'assistant ZirconAI") + "&body=" + body;
    }
    function typing() {
      var t = add('<span class="zca-typing"><span></span><span></span><span></span></span>', "bot");
      return t;
    }
    function local(text) {
      var l = detectLang(text);
      var hit = answer(text);
      if (hit) return hit[l];
      return l === "en"
        ? "I don't have a precise answer to that yet. A ZirconAI team member can help: <a href=\"en-contact.html\">contact form</a> or <a href=\"mailto:" + MAIL + "\">" + MAIL + "</a>. You can also ask me about our products, AI agents, AI Skills or AI costs."
        : "Je n'ai pas encore de réponse précise à cette question. Un membre de l'équipe ZirconAI peut vous aider : <a href=\"contact.html\">formulaire de contact</a> ou <a href=\"mailto:" + MAIL + "\">" + MAIL + "</a>. Vous pouvez aussi m'interroger sur nos produits, nos agents IA, les AI Skills ou les coûts de l'IA.";
    }
    function remote(text, agent) {
      var ctrl = typeof AbortController !== "undefined" ? new AbortController() : null;
      var timer = setTimeout(function () { if (ctrl) ctrl.abort(); }, 15000);
      return fetch(ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ agent: agent || "victor", messages: history.slice(-10), page: location.pathname, lang: detectLang(text) }),
        signal: ctrl ? ctrl.signal : undefined
      }).then(function (r) {
        clearTimeout(timer);
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      }).then(function (j) {
        if (!j || !j.reply) throw new Error("empty");
        return fmt(String(j.reply).slice(0, 4000));
      });
    }
    function send(text) {
      text = String(text || "").trim().slice(0, 500);
      if (!text) return;
      add(esc(text), "me");
      history.push({ role: "user", content: text });
      var t = typing();
      var done = function (html) {
        t.remove();
        add(html, "bot");
        history.push({ role: "assistant", content: html.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim() });
        renderQuick(detectLang(text));
      };
      if (ENDPOINT) {
        remote(text).then(done).catch(function () { done(local(text)); });
      } else {
        setTimeout(function () { done(local(text)); }, 450 + Math.random() * 400);
      }
    }
    function open() {
      panel.classList.add("open");
      launch.setAttribute("aria-expanded", "true");
      if (!started) {
        started = true;
        var l = lang();
        add(l === "en"
          ? "Hello 👋 I'm <b>Victor</b>, ZirconAI's Chief AI Orchestrator. I'm in concierge mode on this site: ask me about our <b>products</b>, <b>AI agents</b>, <b>AI Skills</b> or <b>AI cost control</b>."
          : "Bonjour 👋 Je suis <b>Victor</b>, l'orchestrateur IA de ZirconAI. Sur ce site, je suis en mode accueil : interrogez-moi sur nos <b>produits</b>, nos <b>agents IA</b>, les <b>AI Skills</b> ou la <b>maîtrise des coûts IA</b>.", "bot");
        renderQuick(l);
      }
      setTimeout(function () { input.focus(); }, 60);
    }
    function close() {
      panel.classList.remove("open");
      launch.setAttribute("aria-expanded", "false");
      launch.focus();
    }
    launch.addEventListener("click", function () { panel.classList.contains("open") ? close() : open(); });
    panel.querySelector(".zca-x").addEventListener("click", close);
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && panel.classList.contains("open")) close(); });
    form.addEventListener("submit", function (e) { e.preventDefault(); var v = input.value; input.value = ""; send(v); });

    // Public hooks: any element with data-open-assistant opens the widget
    // Used by the AI Team popups: same engine, optional agent routing when ENDPOINT is configured.
    function answerApi(text, agent) {
      text = String(text || "").trim().slice(0, 500);
      if (ENDPOINT) {
        history.push({ role: "user", content: text });
        return remote(text, agent).catch(function () { return local(text); });
      }
      return new Promise(function (res) { setTimeout(function () { res(local(text)); }, 400); });
    }
    window.ZirconAssistant = { open: open, close: close, ask: function (q) { open(); send(q); }, answer: answerApi };
    document.querySelectorAll("[data-open-assistant]").forEach(function (b) {
      b.addEventListener("click", function (e) { e.preventDefault(); open(); });
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
