"""Registre éditorial de la rubrique « Nos réalisations » (customer success, AI Skills, ROI).

Ce fichier tient lieu de CMS : le site étant statique, chaque élément publié passe par ici,
puis par `python3 _projet/build/v2_build.py . && python3 _projet/build/seo_meta.py .`.

RÈGLES (ne jamais les contourner)
- Rien n'est affiché sur le site tant que `status` n'est pas « publie ».
- Un témoignage n'est publié qu'avec une référence d'autorisation écrite (`consent_ref`) et une validation humaine.
- Le nom, le logo, les résultats et le témoignage d'un client exigent chacun une autorisation distincte.
- Un secteur n'est affiché que si `sector_confirmed` est vrai.
- Tout chiffre économique porte un type : constate | estime | potentiel | objectif, et une source.
- Le titre « N entreprises accompagnées » n'affiche que le nombre d'entreprises dont l'accompagnement
  est justifié (`engagement_verified`) ET dont la fiche est validée ou publiée.

Statuts éditoriaux : brouillon → en_attente → valide → publie → archive
"""

EDITORIAL_STATUS = {
    "brouillon": "Brouillon",
    "en_attente": "En attente de validation",
    "valide": "Validé",
    "publie": "Publié",
    "archive": "Archivé",
}
PUBLIC = ("publie",)
COUNTABLE = ("valide", "publie")

GAIN_TYPES = {
    "constate": "Gain constaté — mesuré après mise en production",
    "estime": "Gain estimé — calculé à partir de mesures partielles",
    "potentiel": "Gain potentiel — ordre de grandeur avant projet",
    "objectif": "Objectif prévisionnel — cible fixée avec le client",
}

# Chiffre annoncé par ZirconAI dans le brief de mission. Aucun justificatif n'est présent dans le dépôt
# (le seul « 14 » du site désigne les 14 agents IA). Il n'est PAS affiché tant que les fiches ne le justifient pas.
DECLARED_COMPANIES = 14
LAST_REVIEW = "2026-11-29"


def _company(i):
    return {
        "id": f"entreprise-{i:02d}",
        "label": f"Entreprise {i:02d}",          # libellé public anonymisé
        "name": None,                            # nom réel (interne)
        "name_authorized": False,                # accord écrit pour publier le nom
        "logo_authorized": False,                # accord écrit pour afficher le logo
        "results_authorized": False,             # accord écrit pour publier les résultats chiffrés
        "authorization_ref": None,               # référence du document d'autorisation (interne)
        "engagement_verified": False,            # accompagnement justifié (contrat, bon de commande, facture…)
        "engagement_proof": None,                # référence interne de la preuve — jamais publiée
        "sector": None,
        "sector_confirmed": False,
        "period": None,                          # ex. « mars — juin 2026 »
        "nature": None,                          # conseil | dev_specifique | saas
        "products": [],                          # clés produit (tower, growth, docyra…) uniquement si réellement utilisés
        "problem": None,
        "before": None,
        "objective": None,
        "skills": [],                            # identifiants de AI_CAPABILITIES
        "solutions": [],
        "technologies": [],
        "deliverables": [],                      # skills, agents et workflows livrés
        "results_operational": [],               # [{"text":…, "type": "constate", "source":…}]
        "results_economic": [],
        "productivity": [],
        "testimonial_id": None,
        "case_study_id": None,
        "status": "brouillon",
        "published_at": None,
        "updated_at": None,
    }


COMPANIES = [_company(i) for i in range(1, DECLARED_COMPANIES + 1)]

# Saisies du 29/11/2026 (feuille « Entreprises accompagnées — informations à compléter ») :
# noms et secteurs communiqués par ZirconAI, publication des noms confirmée « Oui » par ZirconAI.
# Preuve d'accompagnement, problématique, solution et résultats : non encore fournis.
_SAISIES = [
    (1, "Novel Pharma", "Pharmaceutique"),
    (2, "NEXTIS Comptabilité", "Comptabilité / expertise comptable"),
    (3, "NextPrompt", "Informatique"),
    (4, "RIVA TECH INNO", "Technologie"),
    (5, "Robost", None),  # secteur à préciser
]
for _i, _name, _sector in _SAISIES:
    COMPANIES[_i - 1].update(
        name=_name, name_authorized=True,
        authorization_ref="Publication du nom confirmée par ZirconAI le 2026-11-29 (feuille de suivi)",
        sector=_sector, sector_confirmed=_sector is not None,
        status="publie", published_at="2026-11-29", updated_at="2026-11-29",
    )

# Témoignages : uniquement des propos réellement recueillis, mot pour mot, avec autorisation écrite.
# Modèle d'entrée :
# {"id": "t-01", "company_id": "entreprise-01", "category": "dirigeant" | "technique" | "metier",
#  "author_name": None, "author_role": "Directeur des opérations", "name_authorized": False,
#  "quote": "…propos exacts…", "context": "…", "collected_on": "2027-01-15", "channel": "entretien visio",
#  "consent_ref": "AUT-2027-001", "consent_date": "2027-01-20", "validated_by": "…", "status": "brouillon"}
TESTIMONIALS = []

# Études de cas : structure en 12 parties. Modèle d'entrée :
# {"id": "cas-01", "company_id": "entreprise-01", "title": "…", "nature": "dev_specifique", "anonymized": True,
#  "authorization_ref": None, "skills": [], "products": [], "status": "brouillon", "published_at": None,
#  "sections": {k: "…" for k in CASE_SECTIONS}, "roi_id": None}
CASE_STUDIES = []

CASE_SECTIONS = [
    ("entreprise", "Présentation de l'entreprise"),
    ("contexte", "Contexte métier"),
    ("probleme", "Problème rencontré"),
    ("analyse", "Analyse de la situation"),
    ("solution", "Solution proposée par ZirconAI"),
    ("architecture", "Architecture technique"),
    ("skills", "AI Skills mobilisées"),
    ("etapes", "Étapes d'implémentation"),
    ("resultats_operationnels", "Résultats opérationnels"),
    ("resultats_economiques", "Résultats économiques"),
    ("retour", "Retour d'expérience"),
    ("perspectives", "Perspectives d'évolution"),
]

# Mesures ROI par réalisation. Modèle d'entrée :
# {"id": "roi-01", "company_id": "entreprise-01", "period": "janv. — juin 2027", "gain_type": "constate",
#  "assumptions": "…", "costs_included": ["implémentation", "API et tokens", "infrastructure", "maintenance"],
#  "time_before_h": None, "time_after_h": None, "operations_automated": None, "hours_saved": None,
#  "opex_before": None, "opex_after": None, "infra_cost": None, "api_cost": None, "maintenance_cost": None,
#  "implementation_cost": None, "extra_revenue": None, "source": "…", "status": "brouillon"}
ROI_RECORDS = []

NATURES = {
    "conseil": ("Prestation de conseil", "Stratégie, cadrage, architecture, feuille de route : ZirconAI conseille, le client décide et exécute ou fait exécuter."),
    "dev_specifique": ("Développement spécifique", "Agents, AI Skills, workflows ou intégrations conçus pour un client et livrés dans son environnement."),
    "saas": ("Produit SaaS ZirconAI", "Un produit de l'écosystème ZirconAI utilisé par le client, avec un statut de disponibilité public."),
}

# ------------------------------------------------------------------ AI Skills — matrice des compétences
# Statuts (alignés sur la mission) :
#   production    : en production dans un produit ZirconAI disponible au public
#   developpe     : développé et déclaré prêt à être déployé (statut « Disponible » de la galerie)
#   test          : en test (bêta)
#   developpement : en développement / démonstration, lié à un produit à venir
#   expertise     : savoir-faire proposé en prestation ; pas d'actif logiciel publié
#   livre         : livré chez un client — réservé aux livraisons documentées et autorisées (aucune à ce jour)
CAP_STATUS = {
    "livre": ("Livré chez un client", "st-available"),
    "production": ("En production", "st-integrated"),
    "developpe": ("Développé", "st-available"),
    "test": ("En test", "st-busy"),
    "developpement": ("En développement", "st-demo"),
    "expertise": ("Expertise (prestation)", "st-compatible"),
}
CAP_MATURITY = {
    "livre": "Éprouvé en conditions réelles chez un client",
    "production": "Opérationnel dans un produit ZirconAI",
    "developpe": "Prêt à déployer, sans déploiement client documenté",
    "test": "Bêta — retours d'usage en cours",
    "developpement": "Conception ou démonstration",
    "expertise": "Savoir-faire mobilisable sur projet",
}
CAP_CATS = [
    ("architecture", "AI Architecture"),
    ("development", "AI Development"),
    ("automation", "AI Business Automation"),
    ("optimization", "AI Optimization"),
    ("governance", "AI Governance & Security"),
]

# (id, cat, nom, description, problème résolu, fonctionnement, technologies, cas d'usage, statut, preuves [(libellé, url)])
AI_CAPABILITIES = [
    # --- AI Architecture
    ("architecture-ia", "architecture", "Architecture IA",
     "Conception d'architectures IA d'entreprise : options, compromis, risques et dossier d'architecture.",
     "Des projets IA lancés sans cadre technique commun, difficiles à sécuriser et à faire évoluer.",
     "Le AI Architecture Advisor Skill structure la décision ; l'architecte ZirconAI produit le dossier d'architecture.",
     ["Modèles généralistes", "Ziricon"], ["Cadrage technique", "Choix cloud / local", "Revue d'architecture"], "developpe",
     [("AI Architecture Advisor Skill", "ai-skills.html#galerie"), ("Ziricon — architecte IA", "ziricon-assistant.html")]),
    ("multi-agents", "architecture", "Architecture multi-agents",
     "Équipes d'agents spécialisés avec rôles, Skills, outils et permissions, coordonnés par un orchestrateur.",
     "Un assistant unique qui ne couvre pas la diversité des tâches métier.",
     "Victor orchestre les agents spécialisés ; chaque agent dispose de Skills et de permissions définies.",
     ["Orchestration multi-agent", "Modèles multi-fournisseurs"], ["Gestion de projet assistée", "Support IT", "Analyse documentaire"], "production",
     [("Équipe IA — 14 agents", "ai-team.html"), ("Smart Tower — orchestration multi-agent", "smart-tower.html")]),
    ("multi-modeles", "architecture", "Architecture multi-modèles",
     "Utilisation coordonnée de plusieurs modèles et fournisseurs sur une même tâche, avec consolidation des résultats.",
     "La dépendance à un seul fournisseur de modèles et l'absence de comparaison des réponses.",
     "Le Multi-Model Orchestration Skill répartit la tâche et consolide les résultats.",
     ["OpenAI", "Anthropic", "Mistral", "Modèles locaux"], ["Workflows multi-agents", "Comparaison de réponses", "Délégation"], "developpe",
     [("Multi-Model Orchestration Skill", "ai-skills.html#galerie")]),
    ("routage", "architecture", "Routage intelligent",
     "Choix automatique du modèle adapté à chaque tâche selon complexité, coût, performance et sensibilité des données.",
     "Des tâches simples traitées par des modèles coûteux, des données sensibles envoyées vers des modèles non approuvés.",
     "L'Intelligent Model Router Skill applique des règles de routage et des stratégies de repli entre fournisseurs.",
     ["Architectures multi-fournisseurs", "Modèles locaux"], ["Sélection du modèle", "Données sensibles vers modèles privés", "Repli fournisseur"], "developpe",
     [("Intelligent Model Router Skill", "ai-cost-intelligence.html#router")]),
    ("orchestration", "architecture", "Orchestration des modèles",
     "Coordination des appels aux modèles et aux agents dans un workflow, avec délégation et consolidation.",
     "Des appels IA dispersés, sans vision d'ensemble ni contrôle de l'enchaînement.",
     "Orchestration par Victor et par le Multi-Model Orchestration Skill.",
     ["Orchestration multi-agent", "API"], ["Workflows multi-étapes", "Délégation entre agents"], "developpe",
     [("Multi-Model Orchestration Skill", "ai-skills.html#galerie"), ("Intelligence connectée", "ai-team.html#connected")]),
    ("contexte", "architecture", "Gestion des contextes et des sessions",
     "Optimisation des fenêtres de contexte et de la mémoire : résumé, sélection de l'information pertinente, sélection RAG.",
     "Des contextes saturés, redondants et coûteux qui dégradent la qualité des réponses.",
     "L'Intelligent Context Manager Skill résume l'historique, élimine les doublons et surveille la fenêtre de contexte. Le moteur MIE (Memory Intelligence Engine, prototype testé) prépare une mémoire réutilisable et traçable et contrôle le budget avant chaque appel.",
     ["RAG", "Architectures multi-fournisseurs"], ["Résumé des conversations", "Sélection du contexte RAG"], "developpe",
     [("Intelligent Context Manager Skill", "ai-cost-intelligence.html#context"),
      ("MIE — Memory Intelligence Engine (prototype testé)", "case-studies.html#mie"),
      ("Code MIE sur GitHub", "https://github.com/masterzirconAI/AIOrderAndmemory")]),
    # --- AI Development
    ("agents", "development", "Développement d'agents IA",
     "Conception d'agents IA spécialisés : rôle, Skills, outils, permissions et collaboration.",
     "Des tâches répétitives ou expertes qui mobilisent des équipes déjà saturées.",
     "Agents propriétaires ZirconAI, intégrés notamment à Smart Tower.",
     ["Modèles multi-fournisseurs", "Orchestration"], ["Assistants de projet", "Agents de support", "Agents d'analyse"], "production",
     [("Équipe IA", "ai-team.html"), ("Smart Tower", "smart-tower.html")]),
    ("llm", "development", "Intégration de LLM",
     "Intégration de modèles de langage cloud ou locaux dans les applications et processus de l'entreprise.",
     "Des modèles IA utilisés hors des outils métier, sans contrôle des données.",
     "Déploiement de LLM locaux, intégrations Azure AI, AWS AI, Google Cloud AI et multi-fournisseurs.",
     ["Azure AI", "AWS AI", "Google Cloud AI", "LLM locaux"], ["IA locale et privée", "IA hybride locale + cloud"], "expertise",
     [("Transformation IA — IA locale & cloud", "transformation-ia.html#ia-locale")]),
    ("api-ia", "development", "Développement d'API IA",
     "Exposition et connexion des capacités IA par API aux systèmes de l'entreprise.",
     "Des capacités IA isolées, impossibles à brancher sur le SI existant.",
     "Intégrations API de Smart Tower ; connexion par API aux systèmes sources et cibles dans ZirconAI Migration (à venir).",
     ["API REST"], ["Intégrations API", "Connecteurs d'entreprise"], "production",
     [("Smart Tower — intégrations API", "smart-tower.html"), ("ZirconAI Migration", "zirconai-migration.html")]),
    ("workflows", "development", "Workflows intelligents",
     "Workflows où l'IA prépare, classe ou propose, et où l'humain valide aux étapes sensibles.",
     "Des processus manuels lents et des automatisations rigides sans jugement.",
     "Workflows automatisés de Smart Tower ; Business Process Automation Skill avec validation humaine.",
     ["n8n", "Power Automate", "API REST"], ["Validation de demandes", "Notifications", "Reporting"], "production",
     [("Smart Tower — workflows automatisés", "smart-tower.html"), ("Business Process Automation Skill", "ai-skills.html#galerie")]),
    ("mcp", "development", "Connecteurs MCP sur mesure",
     "Conception à la demande de connecteurs MCP (Model Context Protocol) qui relient les assistants IA — Claude, ChatGPT, Microsoft Copilot — aux applications et aux données de l'entreprise.",
     "Des assistants IA coupés des outils internes, qui ne peuvent ni lire les données métier ni agir dans les applications.",
     "Un serveur MCP spécifique expose les outils et ressources métier choisis, avec authentification, droits d'accès par utilisateur et journalisation des appels.",
     ["Model Context Protocol (MCP)", "API REST", "OAuth 2.0"], ["Accès aux données métier", "Actions dans les applications internes", "Assistants connectés au SI"], "livre",
     [("Transformation IA — connecteurs MCP", "transformation-ia.html#mcp"), ("Réalisations MCP", "transformation-ia.html#mcp-realisations")]),
    ("process", "development", "Automatisation des processus",
     "Modélisation et automatisation de processus métier avec human-in-the-loop.",
     "Des tâches répétitives à faible valeur ajoutée.",
     "Business Process Automation Skill.",
     ["n8n", "Power Automate", "API REST"], ["Validation de demandes", "Reporting"], "developpe",
     [("Business Process Automation Skill", "ai-skills.html#galerie")]),
    ("saas", "development", "Développement de solutions SaaS",
     "Conception, publication, exploitation et maintenance de produits SaaS intelligents.",
     "Le besoin d'outils IA prêts à l'emploi plutôt que de projets sur mesure.",
     "ZirconAI publie Smart Tower et GrowthAI (disponibles) ; d'autres produits sont en bêta ou à venir.",
     ["Architecture SaaS", "Multi-tenant"], ["Gestion de projet IA", "SEO, GEO et prospection"], "production",
     [("Produits ZirconAI", "produits.html")]),
    # --- AI Business Automation
    ("documentaire", "automation", "Automatisation documentaire",
     "Lecture, compréhension et routage des documents selon leur type et leur contenu.",
     "Des documents entrants traités à la main, mal classés, difficiles à retrouver.",
     "Intelligent Document Processing Skill, destiné à DOCYRA AI (à venir).",
     ["OCR", "Classification", "Workflows"], ["Courriers entrants", "Dossiers clients", "Archivage"], "developpement",
     [("DOCYRA AI", "docyra-ai.html"), ("Galerie des Skills", "ai-skills.html#galerie")]),
    ("ocr", "automation", "OCR intelligent",
     "Reconnaissance de texte suivie d'une extraction structurée des informations.",
     "Des documents scannés inexploitables par les systèmes.",
     "Advanced OCR & Metadata Extraction Skill, présenté en démonstration.",
     ["Moteurs OCR"], ["Factures", "Contrats", "Formulaires"], "developpement",
     [("Galerie des Skills", "ai-skills.html#galerie")]),
    ("classification", "automation", "Classification automatique",
     "Classement des documents par type et contenu pour les router vers le bon circuit.",
     "Des documents mal orientés qui ralentissent les traitements.",
     "Intelligent Document Processing Skill (démonstration), prévu dans DOCYRA AI.",
     ["Classification", "OCR"], ["Courriers entrants", "Archivage"], "developpement",
     [("DOCYRA AI", "docyra-ai.html")]),
    ("extraction", "automation", "Extraction de données",
     "Extraction des métadonnées clés : dates, montants, parties, références.",
     "Une ressaisie manuelle source d'erreurs.",
     "Advanced OCR & Metadata Extraction Skill (démonstration).",
     ["OCR", "Extraction de métadonnées"], ["Factures", "Contrats"], "developpement",
     [("Galerie des Skills", "ai-skills.html#galerie")]),
    ("bpa", "automation", "Automatisation des processus métiers",
     "Automatisation des circuits de validation, notifications et reporting.",
     "Des circuits de validation lents et peu traçables.",
     "Business Process Automation Skill, avec validation humaine aux étapes sensibles.",
     ["n8n", "Power Automate"], ["Validation de demandes", "Notifications"], "developpe",
     [("Business Process Automation Skill", "ai-skills.html#galerie")]),
    ("rapports", "automation", "Génération de rapports",
     "Production de rapports d'avancement et de tableaux de bord à partir des données du projet.",
     "Des rapports produits à la main, en retard sur la réalité.",
     "Reporting intelligent de Smart Tower, appuyé par le Project Management Intelligence Skill (intégré).",
     ["Smart Tower"], ["Rapports d'avancement", "Tableaux de bord projet"], "production",
     [("Smart Tower", "smart-tower.html"), ("Project Management Intelligence Skill", "ai-skills.html#galerie")]),
    # --- AI Optimization
    ("tokens", "optimization", "Optimisation des tokens",
     "Réduction de la consommation inutile de tokens, mesurée avant et après optimisation.",
     "Des prompts longs, un contexte redondant et des appels inutiles qui font grimper la facture.",
     "Token Optimizer Skill.",
     ["Architectures multi-fournisseurs", "Modèles locaux"], ["Taille des prompts", "Contexte redondant", "Longueur des réponses"], "developpe",
     [("Token Optimizer Skill", "ai-cost-intelligence.html#token")]),
    ("couts-api", "optimization", "Réduction des coûts des API",
     "Budgets IA, alertes de seuil et prévision des dépenses par modèle, projet et fournisseur.",
     "Des dépenses IA imprévisibles, découvertes en fin de mois.",
     "AI Budget Guardian Skill et AI Cost Forecasting Skill.",
     ["Architectures multi-fournisseurs"], ["Budgets IA", "Détection des dépassements", "Prévisions mensuelles"], "developpe",
     [("AI Cost Intelligence", "ai-cost-intelligence.html")]),
    ("routage-perf", "optimization", "Routage selon les performances des modèles",
     "Choix du modèle selon le ratio coût / performance observé.",
     "Un modèle unique utilisé pour tout, quel que soit son rapport coût / qualité.",
     "Intelligent Model Router Skill associé à l'AI Provider Performance Analyst Skill.",
     ["Architectures multi-fournisseurs"], ["Équilibre coût / performance", "Recommandations de substitution"], "developpe",
     [("Intelligent Model Router Skill", "ai-cost-intelligence.html#router"), ("AI Provider Performance Analyst Skill", "ai-cost-intelligence.html#provider")]),
    ("qualite", "optimization", "Évaluation de la qualité des réponses",
     "Évaluation de la qualité, de la fiabilité et de la latence des réponses des modèles.",
     "L'impossibilité de comparer objectivement modèles et fournisseurs.",
     "AI Provider Performance Analyst Skill.",
     ["Architectures multi-fournisseurs"], ["Qualité des réponses", "Fiabilité des modèles", "Latence"], "developpe",
     [("AI Provider Performance Analyst Skill", "ai-cost-intelligence.html#provider")]),
    ("monitoring", "optimization", "Monitoring des performances",
     "Suivi de la performance des modèles et des projets.",
     "Des dérives de qualité ou de délais détectées trop tard.",
     "Suivi de la performance dans Smart Tower ; suivi des modèles par l'AI Provider Performance Analyst Skill.",
     ["Smart Tower", "Tableaux de bord"], ["Suivi de la performance projet", "Suivi des modèles"], "production",
     [("Smart Tower", "smart-tower.html")]),
    ("infra", "optimization", "Optimisation de l'infrastructure",
     "Diagnostic et recommandations sur l'infrastructure, les déploiements et la supervision.",
     "Des incidents récurrents et une capacité mal dimensionnée.",
     "DevOps & Infrastructure Intelligence Skill.",
     ["Cloud", "On-premise", "CI/CD"], ["Analyse d'incidents", "Pipelines CI/CD", "Capacité"], "developpe",
     [("DevOps & Infrastructure Intelligence Skill", "ai-skills.html#galerie")]),
    # --- AI Governance & Security
    ("acces", "governance", "Gestion des accès",
     "Recherche dans la connaissance d'entreprise en respectant les droits d'accès de chaque utilisateur.",
     "Des assistants IA qui exposent des documents à des personnes non autorisées.",
     "Enterprise Knowledge & RAG Skill avec contrôle d'accès ; permissions définies pour chaque agent.",
     ["Bases vectorielles", "Microsoft 365"], ["Base de connaissances", "Support interne"], "developpe",
     [("Enterprise Knowledge & RAG Skill", "ai-skills.html#galerie")]),
    ("donnees", "governance", "Sécurité des données",
     "Protection des données utilisées avec l'IA : modèles locaux ou privés pour les données sensibles, pseudonymisation, chiffrement.",
     "La crainte de voir des données sensibles quitter l'entreprise via l'IA.",
     "Routage des données sensibles vers des modèles approuvés ; démarche de cybersécurité IA.",
     ["IA locale", "Chiffrement", "Pseudonymisation"], ["IA privée", "Souveraineté des données"], "expertise",
     [("Cybersécurité IA", "security.html"), ("IA locale & privée", "transformation-ia.html#ia-locale")]),
    ("gouvernance", "governance", "Gouvernance IA",
     "Cadre de décision, rôles, règles d'usage et feuille de route de l'IA dans l'organisation.",
     "Des usages IA non coordonnés, sans règles ni responsables.",
     "Évaluation de la maturité IA, feuille de route et stratégie d'adoption.",
     ["Méthode ZirconAI"], ["Feuille de route IA", "Adoption de l'IA"], "expertise",
     [("Stratégie IA", "transformation-ia.html#strategie"), ("Méthode", "methode.html")]),
    ("tracabilite", "governance", "Traçabilité",
     "Historique des versions, circuits d'approbation et pistes d'audit des documents et des décisions.",
     "L'impossibilité de savoir qui a validé quoi, et quand.",
     "Gestion des versions et pistes d'audit prévues dans DOCYRA AI (à venir).",
     ["ECM", "Pistes d'audit"], ["Cycle de vie documentaire", "Audit"], "developpement",
     [("DOCYRA AI", "docyra-ai.html")]),
    ("supervision", "governance", "Supervision des agents",
     "Pilotage des IA de développement : analyse des demandes, mobilisation de l'équipe et suivi jusqu'à la livraison.",
     "Des agents IA qui agissent sans contrôle humain ni suivi.",
     "Intelligence SaaS Control Tower (bêta) : Victor analyse, l'assistant AMOA compare à l'existant, le chef de projet assistant IA suit.",
     ["Orchestration par Victor"], ["Évolutions de SaaS existants", "Suivi de livraison"], "test",
     [("Intelligence SaaS Control Tower", "saas-control-tower.html")]),
    ("risques", "governance", "Gestion des risques",
     "Identification et suivi des risques des projets et des choix d'architecture IA.",
     "Des risques projet ou techniques identifiés trop tard.",
     "Analyse des risques projet dans Smart Tower ; analyse des risques dans l'AI Architecture Advisor Skill.",
     ["Smart Tower"], ["Analyse des risques projet", "Revue d'architecture"], "production",
     [("Smart Tower", "smart-tower.html"), ("AI Architecture Advisor Skill", "ai-skills.html#galerie")]),
]

# Réalisations documentées par compétence (déclarées par ZirconAI le 29/11/2026).
# Client non nommé ; taux de réussite non encore communiqué : ne rien afficher tant que "success_rate" est None.
CAP_DELIVERIES = {
    "mcp": [
        {"title": "Connecteur MCP : plateforme d'audit ↔ Claude", "period": "Début 2026", "client": "Client non nommé — plateforme d'audit",
         "what": "Connecteur MCP sur mesure qui donne à Claude un accès contrôlé aux données et aux fonctions d'une plateforme d'audit.",
         "success_rate": None, "success_basis": None},
        {"title": "Connecteur MCP : plateforme d'audit ↔ ChatGPT", "period": "Début 2026", "client": "Client non nommé — plateforme d'audit",
         "what": "Connecteur MCP sur mesure qui relie la même plateforme d'audit à ChatGPT.",
         "success_rate": None, "success_basis": None},
    ],
}

# Réalisations internes hors catalogue SaaS (statut repris du dépôt de code ; vérifié le 29/11/2026).
INTERNAL_PROJECTS = [
    {"id": "mie", "name": "MIE — Memory Intelligence Engine", "status": "Prototype testé", "status_cls": "st-demo",
     "version": "0.1.0", "repo": "https://github.com/masterzirconAI/AIOrderAndmemory",
     "need": "Donner aux assistants IA une mémoire et un contexte réutilisables, sans relire les mêmes documents et sans dépasser le budget prévu.",
     "solution": "Moteur de mémoire, de contexte et d'orchestration multi-agents, indépendant des fournisseurs d'IA : il prépare une connaissance réutilisable à partir de documents et d'API, transmet un contexte compact aux assistants et contrôle le coût avant chaque exécution.",
     "delivered": ["API REST (FastAPI) : état du service et catalogue des fournisseurs d'IA",
                   "Registre des fournisseurs avec leurs capacités et leurs tarifs",
                   "Choix du fournisseur selon le coût, avec plafond de budget par tâche : l'exécution est refusée si le plafond est dépassé",
                   "Empreinte SHA-256 des documents, pour ne pas retraiter un contenu inchangé",
                   "Modèle de « capsules de connaissance » avec traçabilité des sources",
                   "5 tests automatisés, tous réussis"],
     "roadmap": ["Base PostgreSQL et isolation par client", "Connexions réelles aux fournisseurs et clés propres (BYOK)",
                 "Lecture sécurisée des PDF et documents Office, OCR", "Orchestration multi-agents distribuée",
                 "Serveur MCP pour les assistants IA", "Mesure de l'usage et facturation"],
     "tech": ["Python 3.11", "FastAPI", "Pydantic", "pytest"],
     "skills": ["routage", "couts-api", "contexte", "orchestration"]},
]

# Produits : besoin, valeur, AI Skills associées (identifiants AI_CAPABILITIES). Statut repris de v2_data.PRODUCTS.
PRODUCT_LINKS = {
    "tower": ("Piloter des projets avec des équipes humaines et des agents IA", ["multi-agents", "agents", "workflows", "rapports", "monitoring", "risques", "api-ia"]),
    "growth": ("Gérer SEO, visibilité dans les moteurs de réponse IA (GEO) et prospection", ["saas"]),
    "docyra": ("Transformer les documents en connaissance recherchable et actionnable", ["documentaire", "ocr", "classification", "extraction", "tracabilite"]),
    "control": ("Contrôler les IA qui font évoluer des SaaS existants", ["supervision", "orchestration"]),
    "migration": ("Lancer et suivre des migrations de données et de documents", ["api-ia"]),
    "academy": ("Former les équipes à l'IA et aux agents IA", []),
}

# ------------------------------------------------------------------ simulateur ROI : valeurs d'exemple (saisies, pas des résultats)
SIM_DEFAULTS = {"people": 10, "rate": 45, "hours": 5, "auto": 30, "project": 30000, "run": 500}
