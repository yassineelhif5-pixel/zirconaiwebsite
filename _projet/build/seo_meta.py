"""Titres (≤ 65 car.) et meta descriptions (≤ 160 car.) optimisés pour Google.
À lancer après v2_build.py :  python3 _projet/build/seo_meta.py .
Met à jour <title>, meta description, og:title/og:description et twitter:title/twitter:description."""
import re, sys, pathlib, html

META = {
    "index.html": ("ZirconAI Technology | Expert IA à Paris : SaaS et agents IA",
                   "ZirconAI Technology : stratégie, architecture, agents IA, AI Skills, migration et coûts de l'IA. Tout l'écosystème IA. Essayez Smart Tower gratuitement."),
    "en.html": ("ZirconAI Technology | End-to-End AI: SaaS & AI Agents",
                "ZirconAI Technology: strategy, architecture, AI agents, AI Skills, migration and AI costs, the whole AI ecosystem. Try Smart Tower for free."),
    "produits.html": ("Produits SaaS IA : Smart Tower, GrowthAI, DOCYRA AI | ZirconAI",
                      "Smart Tower (gestion de projet IA, essai gratuit), GrowthAI (SEO, GEO, prospection), DOCYRA AI et ZirconAI Academy : les SaaS de ZirconAI."),
    "smart-tower.html": ("Smart Tower : logiciel de gestion de projet IA | Essai gratuit",
                         "Planifiez, pilotez et optimisez vos projets avec des agents IA : tâches, risques, jalons, temps, tests et QA. Essai gratuit de Smart Tower."),
    "en-smart-tower.html": ("Smart Tower | AI-Powered Project Management — Free Trial",
                            "Plan, run and optimise projects with AI agents: tasks, risks, milestones, time tracking, test and QA management. Start your free Smart Tower trial."),
    "growthai.html": ("GrowthAI : SaaS SEO, GEO et prospection par l'IA | ZirconAI",
                      "GrowthAI gère votre SEO, votre visibilité dans ChatGPT, Perplexity et Gemini (GEO) et vos campagnes de prospection, dans une seule plateforme."),
    "en-growthai.html": ("GrowthAI | AI-Powered SEO, GEO & Prospecting SaaS",
                         "GrowthAI manages your SEO, your visibility in ChatGPT, Perplexity and Gemini (GEO) and your prospecting campaigns in one platform."),
    "zirconai-migration.html": ("ZirconAI Migration : migration de données et documents",
                                "Lancez et suivez en temps réel la migration de vos données et documents, de tout système vers un SaaS ou le cloud. Disponible le 3 janvier 2027."),
    "en-zirconai-migration.html": ("ZirconAI Migration | Data & Document Migration SaaS",
                                   "Launch and track your data and document migrations in real time, from any system to SaaS or cloud. Available on 3 January 2027."),
    "saas-control-tower.html": ("Intelligence SaaS Control Tower : piloter les IA de dev",
                                "Victor analyse vos demandes d'évolution, l'assistant AMOA compare l'existant, l'équipe est mobilisée et suivie. Bêta, sortie le 3 janvier 2027."),
    "en-saas-control-tower.html": ("Intelligence SaaS Control Tower | Steer Development AIs",
                                   "Victor analyses change requests, the AMOA assistant compares the existing product, the team is engaged and tracked. Beta, launch 3 January 2027."),
    "docyra-ai.html": ("DOCYRA AI : gestion documentaire intelligente (ECM IA)",
                       "OCR, classification, recherche sémantique, RAG et workflows : DOCYRA AI, la future GED propulsée par l'IA. Rejoignez la liste d'attente."),
    "en-docyra-ai.html": ("DOCYRA AI | Intelligent Document Management (AI ECM)",
                          "OCR, classification, semantic search, RAG and workflows: DOCYRA AI, the upcoming AI-powered ECM. Join the waiting list."),
    "zirconai-academy.html": ("ZirconAI Academy : formation à l'IA et aux agents IA",
                              "IA générative, LLM, agents, RAG, prompt engineering, architecture IA : la future plateforme de formation professionnelle de ZirconAI."),
    "en-zirconai-academy.html": ("ZirconAI Academy | Learn AI. Build Skills.",
                                 "Generative AI, LLMs, agents, RAG, prompt engineering, AI architecture: ZirconAI's upcoming professional AI learning platform."),
    "ai-team.html": ("Équipe IA : 14 agents IA orchestrés par Victor | ZirconAI",
                     "Victor, Nathalie, Rodolphe, Saphir, Samantha… Découvrez les 14 agents IA spécialisés de ZirconAI, leurs rôles, Skills et collaborations."),
    "en-ai-team.html": ("AI Team: 14 Specialised AI Agents Led by Victor | ZirconAI",
                        "Victor, Nathalie, Rodolphe, Saphir, Samantha… Meet ZirconAI's 14 specialised AI agents, their roles, Skills and collaborations."),
    "ai-skills.html": ("AI Skills : compétences IA livrées et Skills sur mesure | ZirconAI",
                       "Conception, intégration multi-modèles, évaluation et maintenance d'AI Skills : gestion de projet, documents, RAG, SQL, DevOps, coûts IA."),
    "ai-cost-intelligence.html": ("Optimisation des coûts IA et des tokens | ZirconAI",
                                  "Budgets IA, optimisation des tokens, routage intelligent des modèles, prévision des dépenses : maîtrisez les coûts de votre IA."),
    "en-ai-cost-intelligence.html": ("AI Cost Optimization & Token Optimization | ZirconAI",
                                     "AI budgets, token optimization, intelligent model routing and spend forecasting: keep your AI costs under control."),
    "transformation-ia.html": ("Transformation IA des entreprises : stratégie et IA | ZirconAI",
                               "Stratégie IA, architecture multi-agent, connecteurs MCP sur mesure, IA locale, cloud hybride et RAG : faites de votre entreprise une organisation IA."),
    "migration-intelligente.html": ("Migration IT intelligente vers l'IA, de bout en bout | ZirconAI",
                                    "Audit, stratégie, migration des données et applications, intégration de l'IA, tests et exploitation : modernisez votre SI avec ZirconAI."),
    "technologies.html": ("Écosystème IA et démonstrations d'architecture | ZirconAI",
                          "Modèles d'IA, cloud, Microsoft 365, SAP, ServiceNow, n8n, bases vectorielles : l'écosystème que ZirconAI intègre et 6 architectures types."),
    "etudes-de-cas.html": ("IA en entreprise : Morgan Stanley, Moderna, Siemens | ZirconAI",
                           "Trois adoptions de l'IA documentées publiquement, analysées de façon indépendante et sourcée : connaissance, transformation, IA industrielle."),
    "contact.html": ("Contact ZirconAI : projet IA, démo ou devis",
                     "Smart Tower, GrowthAI, transformation IA, AI Skills ou coûts de l'IA : décrivez votre projet, nous vous répondons rapidement."),
    "en-contact.html": ("Contact ZirconAI: AI Project, Demo or Quote",
                        "Smart Tower, GrowthAI, AI transformation, AI Skills or AI costs: tell us about your project and we will get back to you quickly."),
    "blog.html": ("Blog ZirconAI : IA, données, agents et cybersécurité",
                  "Analyses des architectes ZirconAI : protection des données face à l'IA, agents IA, AI Skills et maîtrise des coûts de l'IA."),
    "apropos.html": ("À propos de ZirconAI : entreprise technologique de l'IA à Paris",
                     "ZirconAI, entreprise technologique de l'intelligence artificielle basée à Paris : SaaS, agents IA, transformation IA. France, Europe, Maghreb."),
    "ziricon-assistant.html": ("Ziricon : assistant IA architecte de solutions (gratuit)",
                               "Ziricon, l'architecte IA gratuit de ZirconAI : cadrez une mission technique, comparez des options d'architecture et générez un document."),
    "success-stories.html": ("Nos réalisations : transformations IA accompagnées | ZirconAI",
                             "Réalisations ZirconAI : entreprises accompagnées, solutions IA livrées, AI Skills, études de cas, témoignages et ROI mesuré."),
    "success-stories-14-companies.html": ("Entreprises accompagnées en transformation IA | ZirconAI",
                                          "Fiches des entreprises accompagnées par ZirconAI : problématique, solution IA, compétences, technologies et résultats vérifiés."),
    "temoignages.html": ("Témoignages clients : transformation IA | ZirconAI",
                         "Retours d'expérience de dirigeants, d'équipes techniques et d'utilisateurs métiers accompagnés par ZirconAI, publiés avec autorisation."),
    "ai-business-roi.html": ("ROI de l'IA : méthode et simulateur gratuit | ZirconAI",
                             "Mesurez la rentabilité de vos projets IA : formules du ROI, gains constatés ou estimés, coûts des tokens et simulateur ROI gratuit."),
    "case-studies.html": ("Études de cas : transformations IA réelles | ZirconAI",
                          "Études de cas ZirconAI en 12 étapes : problème, analyse, solution IA, architecture, AI Skills, résultats opérationnels et économiques."),
    "notre-fondateur.html": ("Notre fondateur : parcours et certifications | ZirconAI",
                             "Le fondateur de ZirconAI, créateur de l'orchestrateur IA Victor : 18 ans d'expérience, certifié Claude, Copilot, Azure et AWS."),
}

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
e = lambda s: html.escape(s, quote=True)
for f, (t, d) in META.items():
    assert len(t) <= 66, (f, len(t))
    assert 70 <= len(d) <= 160, (f, len(d))
    p = root / f
    s = p.read_text(encoding="utf-8")
    s, n = re.subn(r"<title>.*?</title>", f"<title>{e(t)}</title>", s, count=1, flags=re.S)
    assert n == 1, f
    for pat, val in [
        (r'<meta (?:content="[^"]*" name="description"|name="description" content="[^"]*")\s*/?>', f'<meta content="{e(d)}" name="description"/>'),
        (r'<meta (?:content="[^"]*" property="og:title"|property="og:title" content="[^"]*")\s*/?>', f'<meta content="{e(t)}" property="og:title"/>'),
        (r'<meta (?:content="[^"]*" property="og:description"|property="og:description" content="[^"]*")\s*/?>', f'<meta content="{e(d)}" property="og:description"/>'),
        (r'<meta (?:content="[^"]*" name="twitter:title"|name="twitter:title" content="[^"]*")\s*/?>', f'<meta content="{e(t)}" name="twitter:title"/>'),
        (r'<meta (?:content="[^"]*" name="twitter:description"|name="twitter:description" content="[^"]*")\s*/?>', f'<meta content="{e(d)}" name="twitter:description"/>'),
    ]:
        s = re.sub(pat, lambda m, v=val: v, s, count=1)
    p.write_text(s, encoding="utf-8")
print("meta mis à jour :", len(META), "pages")
