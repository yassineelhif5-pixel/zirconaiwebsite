"""Content data for the v2 site (FR + EN)."""

TOWER = "https://www.smarttowerproject.zirconai.fr/"
GROWTH = "https://growthai.zirconai.fr/"
MAIL = "ContactAI@zirconai.fr"
BLOG_URL = "https://infosetarchitectureszirocanai.blogspot.com/"
# Réseaux sociaux officiels (adresses publiques)
SOCIAL = [
    ("LinkedIn", "https://www.linkedin.com/company/zirconai-tech/", "in"),
    ("Facebook", "https://www.facebook.com/profile.php?id=61592434586424", "f"),
    ("YouTube", "https://www.youtube.com/@zirconai", "▶"),
    ("GitHub", "https://github.com/masterzirconAI", "</>"),
]

# ------------------------------------------------------------------ products
PRODUCTS = {
    "tower": dict(
        name="Smart Tower Project", status="available", fr_slug="smart-tower.html", en_slug="en-smart-tower.html",
        cat=("SaaS de gestion de projet propulsé par l'IA", "AI-Powered Project Management SaaS"),
        pos=("Gestion de projet intelligente & orchestration humain-IA", "Intelligent Project Management & Human-AI Orchestration"),
        msg=("Une plateforme intelligente pour planifier, exécuter, piloter et optimiser tout le cycle de vie de vos projets.",
             "One intelligent platform to plan, execute, monitor and optimize your entire project lifecycle."),
        desc=("Smart Tower est une plateforme SaaS intelligente qui gère le cycle de vie complet de tout type de projet grâce à la collaboration entre les humains et l'intelligence artificielle.",
              "Smart Tower is an intelligent SaaS platform designed to manage the complete lifecycle of any type of project through collaboration between humans and artificial intelligence."),
        groups=[
            (("Planifier", "Plan"), [("Planification intelligente des projets", "Intelligent project planning"), ("Gestion du cycle de vie des projets", "Project lifecycle management"), ("Gestion des tâches", "Task management"), ("Allocation des ressources", "Resource allocation"), ("Gestion de portefeuille de projets", "Project portfolio management")]),
            (("Collaborer avec l'IA", "Collaborate with AI"), [("Assistants IA de projet", "AI project assistants"), ("Agents IA autonomes et spécialisés", "Autonomous and specialized AI agents"), ("Orchestration multi-agent", "Multi-agent orchestration"), ("Collaboration humain-IA", "Human-AI collaboration"), ("Workflows automatisés", "Automated workflows")]),
            (("Piloter", "Monitor"), [("Analyse des risques projet", "Project risk analysis"), ("Suivi des jalons", "Milestone tracking"), ("Suivi du temps projet", "Project time tracking"), ("Gestion des tests et de la QA", "Test and QA management"), ("Suivi de la performance", "Performance monitoring")]),
            (("Décider et connecter", "Decide and connect"), [("Reporting intelligent", "Intelligent reporting"), ("Tableaux de bord projet", "Project dashboards"), ("Intégrations API", "API integrations")]),
        ]),
    "control": dict(
        name="Intelligence SaaS Control Tower", status="soon", fr_slug="saas-control-tower.html", en_slug="en-saas-control-tower.html",
        release=("Bêta — publication le 3 janvier 2027", "Beta — launching on 3 January 2027"), release_date="2027-01-03",
        cat=("SaaS de pilotage des IA pour le développement de SaaS existants", "AI control SaaS for developing existing SaaS products"),
        pos=("Pilotez les IA qui font évoluer vos SaaS existants", "Steer the AIs that evolve your existing SaaS"),
        msg=("De la demande d'évolution à la livraison : Victor analyse, compare avec l'existant, mobilise développeurs et tech lead, et le chef de projet assistant IA suit tout.",
             "From change request to delivery: Victor analyses, compares with the existing product, engages developers and the tech lead, and the AI project manager assistant tracks everything."),
        desc=("Intelligence SaaS Control Tower est le SaaS de ZirconAI qui contrôle les IA pour développer directement sur des SaaS existants. Chaque demande d'évolution est analysée par Victor, comparée à l'existant par un assistant AMOA, puis confiée aux développeurs et au tech lead, avec un suivi par le chef de projet assistant IA.",
              "Intelligence SaaS Control Tower is ZirconAI's SaaS for controlling AIs that develop directly on existing SaaS products. Each change request is analysed by Victor, compared with the existing product by an AMOA (business analysis) assistant, then handed to developers and the tech lead, with tracking by the AI project manager assistant."),
        workflow=[
            (("Réception de la demande", "Change request received"), ("La demande d'évolution du SaaS existant arrive dans la Control Tower.", "The change request for the existing SaaS arrives in the Control Tower.")),
            (("Analyse par Victor", "Analysis by Victor"), ("Victor, l'orchestrateur IA, analyse la demande et prépare le travail.", "Victor, the AI orchestrator, analyses the request and prepares the work.")),
            (("Assistant AMOA", "AMOA assistant"), ("Victor lance son assistant AMOA, qui compare la demande avec l'existant et gère les évolutions.", "Victor launches his AMOA assistant, which compares the request with the existing product and manages the changes.")),
            (("Mobilisation de l'équipe", "Team engagement"), ("Victor contacte directement les développeurs et le tech lead.", "Victor contacts the developers and the tech lead directly.")),
            (("Suivi de projet", "Project tracking"), ("Le chef de projet assistant IA suit l'avancement jusqu'à la livraison.", "The AI project manager assistant tracks progress through to delivery.")),
        ],
        groups=[
            (("Contrôler les IA", "Control the AIs"), [("Pilotage des IA de développement sur des SaaS existants", "Steering development AIs on existing SaaS products"), ("Orchestration par Victor", "Orchestration by Victor")]),
            (("Analyser les évolutions", "Analyse changes"), [("Assistant AMOA : comparaison avec l'existant", "AMOA assistant: comparison with the existing product"), ("Gestion des évolutions", "Change management")]),
            (("Livrer et suivre", "Deliver and track"), [("Contact direct des développeurs et du tech lead", "Direct contact with developers and the tech lead"), ("Suivi par le chef de projet assistant IA", "Tracking by the AI project manager assistant")]),
        ]),
    "docyra": dict(
        name="DOCYRA AI", status="soon", fr_slug="docyra-ai.html", en_slug="en-docyra-ai.html",
        cat=("SaaS de gestion documentaire intelligente / ECM propulsé par l'IA", "Intelligent Document Management SaaS / AI-Powered ECM"),
        pos=("La nouvelle génération de gestion documentaire intelligente", "The Next Generation of Intelligent Document Management"),
        msg=("Vos documents sont plus que des fichiers. DOCYRA AI les transforme en connaissance métier intelligente, recherchable et actionnable.",
             "Your documents are more than files. DOCYRA AI transforms them into intelligent, searchable and actionable business knowledge."),
        desc=("DOCYRA AI est une plateforme de gestion documentaire intelligente qui combine ECM, OCR, intelligence artificielle, recherche sémantique, découverte documentaire, classification et automatisation intelligente.",
              "DOCYRA AI is an intelligent document management platform combining ECM, OCR, artificial intelligence, semantic search, document discovery, classification and intelligent automation."),
        groups=[
            (("Capturer et comprendre", "Capture and understand"), [("Capture intelligente des documents", "Intelligent document capture"), ("OCR par IA", "AI OCR"), ("Compréhension des documents", "Document understanding"), ("Extraction automatique des métadonnées", "Automatic metadata extraction"), ("Classification des documents", "Document classification"), ("Indexation intelligente", "Intelligent indexing")]),
            (("Rechercher et découvrir", "Search and discover"), [("Recherche sémantique", "Semantic search"), ("Découverte documentaire par IA", "AI-powered document discovery"), ("Recherche conversationnelle", "Conversational document search"), ("RAG et connaissance d'entreprise", "RAG and enterprise knowledge"), ("Assistants documentaires intelligents", "Intelligent document assistants"), ("Analyse de factures et de contrats", "Invoice and contract analysis")]),
            (("Gouverner et automatiser", "Govern and automate"), [("Détection des doublons", "Duplicate detection"), ("Gestion des versions", "Document version management"), ("Automatisation des workflows", "Workflow automation"), ("Circuits d'approbation", "Approval processes"), ("Cycle de vie documentaire", "Document lifecycle management"), ("Sécurité et pistes d'audit", "Security and audit trails")]),
            (("S'intégrer", "Integrate"), [("Architecture multi-tenant", "Multi-tenant architecture"), ("Intégrations Microsoft 365, SharePoint, OneDrive et Teams", "Microsoft 365, SharePoint, OneDrive and Teams integrations")]),
        ]),
    "growth": dict(
        name="GrowthAI", status="available", fr_slug="growthai.html", en_slug="en-growthai.html",
        cat=("SaaS de croissance : SEO, GEO et prospection", "Growth SaaS: SEO, GEO and prospecting"),
        pos=("Votre visibilité et votre prospection, pilotées par l'IA", "Your visibility and prospecting, powered by AI"),
        msg=("Une seule plateforme pour gérer votre référencement naturel, votre visibilité dans les moteurs de réponse IA et vos campagnes de prospection.",
             "One platform to manage your search rankings, your visibility in AI answer engines and your prospecting campaigns."),
        desc=("GrowthAI est le SaaS de ZirconAI qui gère le SEO, le GEO (visibilité dans les moteurs de réponse IA comme ChatGPT, Perplexity ou Gemini) et les campagnes de prospection, pour attirer et convertir plus de clients.",
              "GrowthAI is ZirconAI's SaaS for managing SEO, GEO (visibility in AI answer engines such as ChatGPT, Perplexity or Gemini) and prospecting campaigns, to attract and convert more customers."),
        groups=[
            (("SEO", "SEO"), [("Pilotage du référencement naturel", "Search engine optimisation management"), ("Suivi de la visibilité sur Google et Bing", "Visibility tracking on Google and Bing")]),
            (("GEO", "GEO"), [("Visibilité dans les moteurs de réponse IA", "Visibility in AI answer engines"), ("Présence dans ChatGPT, Perplexity, Gemini et Claude", "Presence in ChatGPT, Perplexity, Gemini and Claude")]),
            (("Prospection", "Prospecting"), [("Gestion des campagnes de prospection", "Prospecting campaign management"), ("Suivi des contacts et des résultats", "Contact and results tracking")]),
        ]),
    "migration": dict(
        name="ZirconAI Migration", status="soon", fr_slug="zirconai-migration.html", en_slug="en-zirconai-migration.html",
        release=("Disponible le 3 janvier 2027", "Available on 3 January 2027"), release_date="2027-01-03",
        cat=("SaaS de migration de données et de documents", "Data & Document Migration SaaS"),
        pos=("Lancez et suivez vos migrations en temps réel", "Launch and track your migrations in real time"),
        msg=("Migrez vos données et documents depuis n'importe quel système vers un SaaS ou un composant cloud, avec un suivi réel à chaque étape.",
             "Migrate your data and documents from any system to a SaaS or cloud component, with real tracking at every step."),
        desc=("ZirconAI Migration aide les entreprises à lancer et à mieux suivre la migration de leurs données et de leurs documents. Grâce aux API, l'outil migre depuis n'importe quel système vers un SaaS ou un composant cloud, avec un suivi en temps réel.",
              "ZirconAI Migration helps companies launch and better track the migration of their data and documents. Using APIs, it migrates from any system to a SaaS or cloud component, with real-time tracking."),
        groups=[
            (("Lancer", "Launch"), [("Préparation et lancement des migrations", "Migration preparation and launch"), ("Connexion aux systèmes sources et cibles par API", "API connections to source and target systems")]),
            (("Migrer", "Migrate"), [("Migration de documents", "Document migration"), ("Migration de données", "Data migration"), ("Depuis n'importe quel système vers un SaaS ou un composant cloud", "From any system to a SaaS or cloud component")]),
            (("Suivre", "Track"), [("Suivi réel de l'avancement des migrations", "Real tracking of migration progress"), ("Visibilité sur chaque étape, de la source à la cible", "Visibility on every step, from source to target")]),
        ]),
    "academy": dict(
        name="ZirconAI Academy", status="soon", fr_slug="zirconai-academy.html", en_slug="en-zirconai-academy.html",
        cat=("SaaS d'apprentissage de l'IA et de développement des compétences", "AI Learning & Skills Development SaaS"),
        pos=("Apprenez l'IA. Développez vos compétences. Transformez votre avenir.", "Learn AI. Build Skills. Transform Your Future."),
        msg=("Transformez la connaissance de l'IA en capacités concrètes.", "Turn AI knowledge into real-world capabilities."),
        desc=("Une plateforme d'apprentissage intelligente dédiée à la formation professionnelle à l'IA, à l'apprentissage pratique et au développement continu des compétences.",
              "An intelligent learning platform dedicated to professional AI training, practical learning and continuous skills development."),
        topics=["AI Fundamentals", "Generative AI", "LLM Engineering", "AI Agents", "Multi-Agent Architecture", "Prompt Engineering", "RAG Architecture", "AI Automation", "AI Architecture", "Local AI & Private AI", "Cloud AI", "AI Skills Engineering", "Multi-Model Orchestration"],
        groups=[
            (("Apprendre", "Learn"), [("Parcours d'apprentissage personnalisés", "Personalized learning paths"), ("Modules de formation", "Training modules"), ("Laboratoires pratiques", "Practical laboratories"), ("Assistant d'apprentissage IA", "AI learning assistant")]),
            (("Mesurer", "Measure"), [("Exercices et évaluations", "Exercises and assessments"), ("Suivi de la progression", "Learning progress tracking"), ("Évaluation des compétences", "Skills evaluation")]),
            (("Pour les entreprises", "For organisations"), [("Gestion de la formation en entreprise", "Enterprise training management"), ("Certifications (lorsqu'elles seront effectivement disponibles)", "Certifications (when actually available)")]),
        ]),
}
PSTATUS = {"available": ("Disponible", "Available"), "soon": ("Bientôt disponible", "Coming soon")}

# ------------------------------------------------------------------ skills gallery
# status: integrated | available | demo
SKILLS = [
    ("Project Management Intelligence Skill", "projet", "integrated", "Gestion de projet",
     "Méthodes, modèles et règles pour planifier, découper, estimer et suivre des projets.", ["Plans de projet", "Analyse des risques", "Rapports d'avancement"], "Smart Tower, modèles multi-fournisseurs"),
    ("Intelligent Document Processing Skill", "documents", "demo", "Documents",
     "Lecture, compréhension et routage des documents selon leur type et leur contenu.", ["Courriers entrants", "Dossiers clients", "Archivage"], "DOCYRA AI (à venir), OCR"),
    ("Advanced OCR & Metadata Extraction Skill", "documents", "demo", "Documents",
     "Extraction structurée des métadonnées (dates, montants, parties, références) après OCR.", ["Factures", "Contrats", "Formulaires"], "DOCYRA AI (à venir), moteurs OCR"),
    ("AI Architecture Advisor Skill", "architecture", "available", "Architecture",
     "Cadre de décision pour concevoir des architectures IA : options, compromis, risques et document d'architecture.", ["Cadrage technique", "Choix cloud / local", "Revue d'architecture"], "Ziricon, modèles généralistes"),
    ("Multi-Model Orchestration Skill", "orchestration", "available", "Orchestration",
     "Coordonne plusieurs modèles et agents sur une même tâche, avec consolidation des résultats.", ["Workflows multi-agents", "Comparaison de réponses", "Délégation"], "OpenAI, Anthropic, Mistral, modèles locaux"),
    ("Intelligent SQL & Database Assistant Skill", "data", "available", "Données",
     "Aide à écrire, expliquer et optimiser des requêtes SQL en respectant les schémas et les droits.", ["Requêtes analytiques", "Optimisation", "Documentation de schéma"], "PostgreSQL, Supabase"),
    ("DevOps & Infrastructure Intelligence Skill", "architecture", "available", "Infrastructure",
     "Diagnostic et recommandations sur l'infrastructure, les déploiements et la supervision.", ["Analyse d'incidents", "Pipelines CI/CD", "Capacité"], "Cloud et on-premise"),
    ("AI Test Engineering Skill", "projet", "available", "Qualité",
     "Génération et priorisation de cas de test, suivi d'exécution et analyse des anomalies.", ["Plans de test", "Tests de non-régression", "QA agile"], "Smart Tower, outils de test"),
    ("Business Process Automation Skill", "orchestration", "available", "Automatisation",
     "Modélise et automatise des processus métier avec validation humaine aux étapes sensibles.", ["Validation de demandes", "Notifications", "Reporting"], "n8n, Power Automate, API REST"),
    ("Enterprise Knowledge & RAG Skill", "data", "available", "Connaissance",
     "Recherche dans la connaissance d'entreprise avec sources citées et contrôle d'accès.", ["Base de connaissances", "Support interne", "Assistants métier"], "Bases vectorielles, Microsoft 365"),
]
SKILL_CATS = [("all", "Toutes"), ("projet", "Projet"), ("documents", "Documents"), ("architecture", "Architecture"), ("orchestration", "Orchestration"), ("data", "Données"), ("cost", "Coûts IA")]
SKILL_STATUS = {"integrated": ("Intégrée", "Integrated"), "available": ("Disponible", "Available"), "demo": ("Démonstration", "Demonstration")}

COST_SKILLS = [
    ("budget", "AI Budget Guardian Skill", ("Gestion intelligente du budget IA", "Intelligent AI budget management"),
     (["Définir des budgets IA", "Suivre la consommation", "Dépenses par modèle", "Dépenses par projet", "Dépenses par service", "Coûts par fournisseur", "Détection des dépassements", "Rapports de consommation", "Prévision des dépenses", "Alertes de seuil"],
      ["Define AI budgets", "Monitor consumption", "Track spending by model", "Track spending by project", "Track spending by department", "Monitor provider costs", "Detect budget overruns", "Generate consumption reports", "Forecast future expenses", "Alert users when thresholds are reached"])),
    ("token", "Token Optimizer Skill", ("Réduire la consommation inutile de tokens", "Reduce unnecessary token consumption"),
     (["Analyse de la taille des prompts", "Optimisation de la structure des prompts", "Réduction du contexte redondant", "Optimisation de l'historique", "Compression du contexte (si supportée)", "Recommandation de taille de modèle", "Réduction des appels inutiles", "Optimisation de la longueur des réponses", "Efficacité des tokens", "Mesure avant / après optimisation"],
      ["Analyze prompt size", "Optimize prompt structures", "Reduce redundant context", "Optimize conversation history", "Apply context compression when supported", "Recommend appropriate model sizes", "Reduce unnecessary model calls", "Optimize response length", "Improve token efficiency", "Track consumption before and after optimization"])),
    ("router", "Intelligent Model Router Skill", ("Choisir le bon modèle pour chaque tâche", "Select the most appropriate model for each task"),
     (["Comparaison des modèles disponibles", "Évaluation de la complexité", "Sélection du modèle", "Équilibre coût / performance", "Règles de routage", "Architectures multi-fournisseurs", "Stratégies de repli", "Données sensibles vers des modèles locaux ou privés approuvés", "Suivi de la performance des modèles"],
      ["Compare available models", "Evaluate task complexity", "Select the appropriate model", "Balance cost and performance", "Apply routing rules", "Support multi-provider architectures", "Manage fallback strategies", "Route sensitive workloads to approved local or private models", "Monitor model performance"])),
    ("forecast", "AI Cost Forecasting Skill", ("Prévoir et maîtriser les dépenses IA", "Predict and control future AI spending"),
     (["Analyse de l'historique", "Estimation de la consommation", "Prévision des budgets mensuels", "Prévu vs réalisé", "Workflows coûteux", "Consommation anormale", "Stratégies de réduction des coûts"],
      ["Analyze historical usage", "Estimate future consumption", "Forecast monthly budgets", "Compare planned and actual usage", "Identify expensive workflows", "Detect abnormal consumption", "Recommend cost reduction strategies"])),
    ("context", "Intelligent Context Manager Skill", ("Optimiser les fenêtres de contexte et la mémoire", "Optimize context windows and memory usage"),
     (["Gestion du contexte", "Résumé des conversations", "Sélection de l'information pertinente", "Optimisation de la mémoire", "Élimination du contexte dupliqué", "Optimisation de la recherche", "Sélection du contexte RAG", "Surveillance de la fenêtre de contexte"],
      ["Context management", "Conversation summarization", "Relevant information selection", "Memory optimization", "Duplicate context elimination", "Retrieval optimization", "RAG context selection", "Context window monitoring"])),
    ("provider", "AI Provider Performance Analyst Skill", ("Évaluer l'efficacité des modèles et fournisseurs", "Evaluate model and provider efficiency"),
     (["Coût par requête", "Consommation de tokens", "Latence", "Qualité des réponses", "Fiabilité des modèles", "Ratio coût / performance", "Recommandations de substitution"],
      ["Compare cost per request", "Compare token usage", "Measure latency", "Evaluate response quality", "Analyze model reliability", "Compare cost-performance ratios", "Recommend model substitutions"])),
]

# ------------------------------------------------------------------ transformation
TRANSFO = [
    ("strategie", ("Stratégie IA", "AI Strategy"), ["Évaluation de la maturité IA", "Identification des cas d'usage métier", "Feuille de route IA", "Stratégie de transformation", "Adoption de l'IA"]),
    ("architecture", ("Architecture IA", "AI Architecture"), ["Architecture IA d'entreprise", "Architecture multi-agent", "Orchestration des modèles", "Intégration par API", "Architecture hybride", "Connectivité des applications d'entreprise"]),
    ("mcp", ("Connecteurs MCP sur mesure", "Custom MCP Connectors"), ["Connecteurs MCP (Model Context Protocol) créés à la demande", "Connexion de Claude, ChatGPT et Microsoft Copilot à vos applications", "Accès sécurisé à vos données métier : authentification et droits par utilisateur", "Actions dans vos outils internes, sous contrôle humain", "Journalisation et supervision des appels", "Maintenance et évolution des connecteurs"]),
    ("ia-locale", ("IA locale & privée", "Local & Private AI"), ["Déploiement de LLM locaux", "Infrastructure IA privée", "IA on-premise", "Souveraineté des données", "Environnements d'inférence privés", "Architectures IA sécurisées"]),
    ("cloud", ("Cloud & IA hybride", "Cloud & Hybrid AI"), ["Azure AI", "AWS AI", "Google Cloud AI", "Intégrations multi-fournisseurs", "IA hybride locale + cloud", "Routage intelligent des modèles"]),
    ("automatisation", ("Automatisation intelligente", "Intelligent Automation"), ["Automatisation des processus métier", "Agents IA", "Orchestration des workflows", "Automatisation documentaire", "Human-in-the-loop", "Automatisation d'entreprise"]),
    ("connaissance", ("Systèmes de connaissance IA", "AI Knowledge Systems"), ["RAG d'entreprise", "Gestion de la connaissance", "Recherche intelligente", "Assistants documentaires", "Intégration de la connaissance métier"]),
]

MIGRATION = [
    ("Découverte & évaluation", ["Analyse de l'infrastructure existante", "Inventaire applicatif", "Cartographie des dépendances", "Évaluation des données", "Risques techniques", "Faisabilité de la migration", "Évaluation de la maturité IA"]),
    ("Stratégie de migration", ["Architecture cible", "Feuille de route de migration", "Estimation des coûts", "Gestion des risques", "Continuité d'activité", "Stratégie de retour arrière"]),
    ("Migration des données et applications", ["Migration documentaire", "Migration de bases de données", "Migration applicative", "Migration cloud", "Migration hybride", "Modernisation des API", "Migration des workflows", "Validation de l'intégrité des données"]),
    ("Intégration de l'IA", ["Intégration de modèles IA", "Déploiement multi-agent", "Intégration des AI Skills", "RAG", "Automatisation intelligente", "Connecteurs IA d'entreprise"]),
    ("Tests & validation", ["Tests fonctionnels", "Tests d'intégration", "Tests de performance", "Tests de sécurité", "Validation des données", "Recette utilisateur"]),
    ("Mise en production & exploitation", ["Déploiement en production", "Supervision", "Gestion des incidents", "Support intelligent", "Maintenance", "Optimisation continue"]),
]

# ------------------------------------------------------------------ technology ecosystem
TECH = [
    ("Modèles d'IA", ["OpenAI", "Anthropic", "Google Gemini", "Microsoft AI", "Mistral AI", "Meta Llama", "DeepSeek"]),
    ("Cloud & infrastructure", ["Microsoft Azure", "AWS", "Google Cloud", "NVIDIA", "OVHcloud"]),
    ("Applications d'entreprise", ["Microsoft 365", "SharePoint", "Teams", "Salesforce", "SAP", "ServiceNow"]),
    ("Automatisation", ["Power Automate", "n8n", "Make", "Zapier", "API REST"]),
    ("Données", ["Supabase", "PostgreSQL", "Redis", "Bases vectorielles", "Elasticsearch"]),
]

DEMOS = [
    ("Intelligence de la connaissance d'entreprise", ["Microsoft 365", "SharePoint", "RAG", "Agents IA"], "Les documents SharePoint sont indexés dans une base vectorielle ; un agent répond aux collaborateurs dans Teams en citant ses sources et en respectant les droits d'accès."),
    ("Traitement intelligent des documents", ["DOCYRA AI", "OCR", "Classification", "Automatisation des workflows"], "Les documents entrants sont lus, classés et enrichis de métadonnées, puis routés vers le bon circuit de validation."),
    ("Gestion de projet intelligente", ["Smart Tower", "Agents IA", "Orchestration multi-modèles"], "Victor confie la planification à Nathalie et l'analyse technique à Raphaël ; Smart Tower centralise les tâches, jalons et décisions validées par l'équipe."),
    ("Entreprise IA hybride", ["LLM local", "Azure", "NVIDIA", "Routage intelligent"], "Les données sensibles sont traitées par un modèle local sur GPU ; les tâches générales partent vers un modèle cloud, selon des règles de routage et de coût."),
    ("Gestion intelligente des services IT", ["ServiceNow", "Teams", "Agents de support IA"], "Romain qualifie les demandes reçues dans Teams, Nathan propose un diagnostic, puis le ticket est créé ou escaladé dans ServiceNow."),
    ("Migration IA d'entreprise", ["Infrastructure cloud", "Migration des données", "Intégration IA", "Supervision"], "Inventaire, migration par vagues avec validation des données, intégration des agents puis supervision continue après la mise en production."),
]

# ------------------------------------------------------------------ case studies (verified public sources)
CASES = [
    dict(company="Morgan Stanley", theme="Connaissance d'entreprise & assistants IA", providers="Morgan Stanley Wealth Management · OpenAI (GPT-4, Whisper)",
         facts=[
             "Morgan Stanley Wealth Management annonce en mars 2023 sa relation avec OpenAI comme unique partenaire stratégique dans la gestion de patrimoine, puis déploie entièrement AI @ Morgan Stanley Assistant en septembre 2023.",
             "L'assistant donne aux conseillers financiers un accès rapide à une base d'environ 100 000 rapports de recherche et documents internes.",
             "En juin 2024, la banque lance AI @ Morgan Stanley Debrief, un outil de synthèse des réunions clients pour les conseillers.",
             "Selon OpenAI, plus de 98 % des équipes de conseillers utilisent activement l'assistant pour retrouver l'information interne.",
         ],
         pattern="Assistant de connaissance interne : recherche dans un corpus documentaire validé, réponses avec sources, synthèse de réunions, et décision qui reste au conseiller humain.",
         zircon="ZirconAI peut concevoir ce type d'architecture pour d'autres organisations : RAG d'entreprise, contrôle d'accès par document, assistants métier (Inès, Noémie) et supervision par Victor.",
         sources=[("Morgan Stanley — communiqué AI @ Morgan Stanley Debrief", "https://www.morganstanley.com/press-releases/ai-at-morgan-stanley-debrief-launch", "26 juin 2024"),
                  ("OpenAI — étude de cas Morgan Stanley", "https://openai.com/index/morgan-stanley/", "consultée le 28 nov. 2026"),
                  ("Fortune — lancement de l'assistant", "https://fortune.com/2023/09/20/morgan-stanley-ai-assistant-answer-investing-personal-finance-queries/", "20 sept. 2023")]),
    dict(company="Moderna", theme="Transformation de l'entreprise par l'IA", providers="Moderna · OpenAI (API, ChatGPT Enterprise)",
         facts=[
             "Moderna collabore avec OpenAI depuis début 2023 ; la collaboration est annoncée publiquement le 24 avril 2024.",
             "Son assistant interne mChat, construit sur l'API d'OpenAI, a été adopté par plus de 80 % des collaborateurs avant le déploiement de ChatGPT Enterprise.",
             "Dans les deux mois suivant l'adoption de ChatGPT Enterprise, l'entreprise rapporte 750 GPT créés, 40 % des utilisateurs actifs hebdomadaires créateurs de GPT et 120 conversations par utilisateur et par semaine en moyenne.",
             "Des cas d'usage couvrent le juridique, la recherche, la production et le commercial, dont un pilote d'analyse de données cliniques (Dose ID).",
         ],
         pattern="Adoption à l'échelle : un socle IA commun, des assistants créés par les métiers, et un programme de conduite du changement et de formation.",
         zircon="ZirconAI peut aider d'autres organisations à bâtir un environnement IA connecté : stratégie d'adoption, Skills métiers, gouvernance des coûts (AI Cost Intelligence) et formation (ZirconAI Academy, à venir).",
         sources=[("OpenAI — étude de cas Moderna", "https://openai.com/index/moderna", "avril 2024"),
                  ("Communiqué Moderna & OpenAI (ACCESSWIRE)", "https://www.streetinsider.com/ACCESS+Newswire/Moderna+and+OpenAI+Collaborate+To+Advance+mRNA+Medicine/23107142.html", "24 avril 2024")]),
    dict(company="Siemens", theme="IA industrielle & opérations connectées", providers="Siemens · Microsoft (Azure OpenAI Service) · Schaeffler (adopteur précoce)",
         facts=[
             "Le 31 octobre 2023, Siemens et Microsoft présentent Siemens Industrial Copilot, un assistant d'IA générative développé conjointement pour améliorer la collaboration humain-machine dans l'industrie.",
             "Le copilote exploite les données d'automatisation et de simulation de la plateforme Siemens Xcelerator et s'appuie sur Azure OpenAI Service.",
             "L'équipementier Schaeffler figure parmi les premiers adopteurs ; une application Teamcenter pour Microsoft Teams est annoncée en parallèle.",
             "En octobre 2024, les deux entreprises annoncent le passage à l'échelle de l'Industrial Copilot pour la génération de code d'automatisation.",
         ],
         pattern="IA connectée aux systèmes opérationnels : un copilote branché sur les données métier et les outils d'ingénierie, au service des équipes terrain.",
         zircon="ZirconAI peut concevoir des architectures d'intégration intelligentes comparables : connecteurs vers les applications métier, agents spécialisés et routage entre modèles cloud et locaux.",
         sources=[("Siemens — communiqué Industrial Copilot", "https://press.siemens.com/global/en/pressrelease/siemens-and-microsoft-partner-drive-cross-industry-ai-adoption", "31 oct. 2023"),
                  ("Microsoft — Siemens and Microsoft scale industrial AI", "https://news.microsoft.com/2024/10/24/siemens-and-microsoft-scale-industrial-ai/", "24 oct. 2024")]),
]

INTERESTS = ["Smart Tower", "GrowthAI", "ZirconAI Migration", "SaaS Control Tower", "DOCYRA AI", "ZirconAI Academy", "AI Transformation", "AI Architecture", "Local & Private AI", "Cloud & Hybrid AI",
             "Intelligent Migration", "AI Skills Engineering", "AI Cost Optimization", "Token Optimization", "AI Agents", "Multi-Model Orchestration", "Partnerships", "Other"]
