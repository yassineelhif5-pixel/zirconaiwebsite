"""AI team data (FR/EN) + original SVG portraits."""
import math, html as H

# status: available | busy | offline | soon
AGENTS = [
    dict(id="victor", name="VICTOR", hue=42, status="available",
         role=("Orchestrateur IA en chef", "Chief AI Orchestrator"),
         quote=("Je connecte l'intelligence. Vous vous concentrez sur les possibilités.", "I connect intelligence. You focus on possibilities."),
         desc=("L'intelligence centrale de l'écosystème ZirconAI. Victor analyse chaque demande, la décompose, choisit les agents spécialisés adaptés, coordonne leur travail et consolide une réponse structurée.",
               "The central intelligence of the ZirconAI ecosystem. Victor analyses each request, breaks it down, selects the right specialised agents, coordinates their work and consolidates a structured answer."),
         caps=(["Analyse des demandes", "Décomposition des objectifs complexes", "Sélection des agents", "Délégation des tâches spécialisées", "Coordination des workflows multi-agents", "Consolidation des résultats", "Supervision de l'exécution"],
               ["Analyses user requests", "Decomposes complex objectives", "Selects the appropriate agents", "Delegates specialised tasks", "Coordinates multi-agent workflows", "Consolidates results", "Supervises task execution"]),
         skills=["Multi-Model Orchestration", "Intelligent Model Router", "Intelligent Context Manager", "AI Budget Guardian"],
         tools=(["Registre des agents", "Routage des modèles", "Journal d'audit"], ["Agent registry", "Model routing", "Audit log"]),
         collab=["nathalie", "noemie", "rodolphe", "saphir", "nathan", "raphael", "samantha", "clara"]),
    dict(id="nathalie", name="NATHALIE", hue=330, status="soon",
         role=("Cheffe de projet IA", "AI Project Manager"), quote=None,
         desc=("Nathalie planifie et pilote les projets : feuilles de route, tâches, jalons, risques et ressources, avec un reporting clair pour l'équipe.",
               "Nathalie plans and steers projects: roadmaps, tasks, milestones, risks and resources, with clear reporting for the team."),
         caps=(["Planification de projet", "Feuilles de route", "Gestion des tâches", "Suivi des jalons", "Analyse des risques", "Planification des ressources", "Reporting projet", "Coordination d'équipe"],
               ["Project planning", "Roadmaps", "Task management", "Milestone tracking", "Risk analysis", "Resource planning", "Project reporting", "Team coordination"]),
         skills=["Project Management Intelligence", "AI Test Engineering"], tools=(["Smart Tower Project", "Calendrier", "Tableaux de bord"], ["Smart Tower Project", "Calendar", "Dashboards"]),
         collab=["victor", "raphael", "clara"]),
    dict(id="noemie", name="NOÉMIE", hue=190, status="soon",
         role=("Assistante de direction IA", "AI Executive Assistant"), quote=None,
         desc=("Noémie organise, résume et oriente : assistance générale, recherche d'information, synthèses, communications et organisation des tâches.",
               "Noémie organises, summarises and guides: general assistance, information research, summaries, communications and task organisation."),
         caps=(["Assistance générale", "Organisation administrative", "Recherche d'information", "Synthèses", "Communications", "Organisation des tâches", "Orientation des utilisateurs"],
               ["General assistance", "Administrative organisation", "Information research", "Summaries", "Communications", "Task organisation", "User orientation"]),
         skills=["Enterprise Knowledge & RAG", "Intelligent Context Manager"], tools=(["Messagerie", "Agenda", "Base documentaire"], ["Email", "Calendar", "Document base"]),
         collab=["victor", "ines", "romain"]),
    dict(id="rodolphe", name="RODOLPHE", hue=210, status="soon",
         role=("Architecte de solutions IA", "AI Solutions Architect"), quote=None,
         desc=("Rodolphe conçoit les architectures d'entreprise : cloud, on-premise et IA hybride, API, intégration applicative et modernisation d'infrastructure.",
               "Rodolphe designs enterprise architectures: cloud, on-premise and hybrid AI, APIs, application integration and infrastructure modernisation."),
         caps=(["Architecture d'entreprise", "Architecture cloud et on-premise", "Architecture IA hybride", "Conception d'API", "Intégration applicative", "Architecture IA", "Modernisation d'infrastructure"],
               ["Enterprise architecture", "Cloud and on-premise architecture", "Hybrid AI architecture", "API design", "Application integration", "AI architecture", "Infrastructure modernisation"]),
         skills=["AI Architecture Advisor", "DevOps & Infrastructure Intelligence", "Multi-Model Orchestration"], tools=(["Générateur de documents d'architecture", "Diagrammes"], ["Architecture document generator", "Diagrams"]),
         collab=["victor", "saphir", "raphael", "samantha"]),
    dict(id="saphir", name="SAPHIR", hue=230, status="soon",
         role=("Spécialiste sécurité IA", "AI Security Specialist"), quote=None,
         desc=("Saphir analyse la sécurité : identités et accès, API, cloud, sécurité des systèmes IA et évaluation des risques. Aucune action intrusive sans autorisation explicite.",
               "Saphir analyses security: identity and access, APIs, cloud, AI system security and risk assessment. No intrusive action without explicit authorisation."),
         caps=(["Analyse de cybersécurité", "Gestion des identités et des accès", "Sécurité des API", "Sécurité de l'IA", "Sécurité cloud", "Évaluation des risques", "Recommandations d'architecture de sécurité"],
               ["Cybersecurity analysis", "Identity and access management", "API security", "AI security", "Cloud security", "Risk assessment", "Security architecture recommendations"]),
         skills=["AI Architecture Advisor", "DevOps & Infrastructure Intelligence"], tools=(["Analyse de configuration (lecture seule)", "Rapports de risques"], ["Configuration review (read-only)", "Risk reports"]),
         collab=["victor", "rodolphe", "nathan"]),
    dict(id="nathan", name="NATHAN", hue=160, status="soon",
         role=("Support technique IA", "AI Technical Support"), quote=None,
         desc=("Nathan diagnostique les incidents, documente les solutions et qualifie les demandes avant escalade vers un humain.",
               "Nathan diagnoses incidents, documents fixes and qualifies requests before escalating to a human."),
         caps=(["Diagnostic technique", "Analyse d'incidents", "Documentation technique", "Dépannage", "Qualification du support", "Escalade des incidents"],
               ["Technical diagnostics", "Incident analysis", "Technical documentation", "Troubleshooting", "Support qualification", "Incident escalation"]),
         skills=["DevOps & Infrastructure Intelligence", "Intelligent SQL & Database Assistant"], tools=(["Outil de tickets", "Journaux applicatifs (lecture)"], ["Ticketing tool", "Application logs (read)"]),
         collab=["victor", "romain", "saphir", "raphael"]),
    dict(id="romain", name="ROMAIN", hue=20, status="soon",
         role=("Helpdesk & support vocal IA", "AI Helpdesk & Voice Support"), quote=None,
         desc=("Romain assure le support de premier niveau par e-mail et, lorsqu'il est connecté à une vraie téléphonie, par la voix : qualification des tickets, résumés d'appels, escalade.",
               "Romain provides first-level support by email and, when connected to a real telephony system, by voice: ticket qualification, call summaries, escalation."),
         caps=(["Support de niveau 1", "Helpdesk", "Assistance utilisateurs", "Qualification des tickets", "Support par e-mail", "Support vocal (si téléphonie connectée)", "Résumés d'appels", "Escalade des incidents"],
               ["First-level support", "Helpdesk", "User assistance", "Ticket qualification", "Email support", "Voice support (when telephony is connected)", "Call summaries", "Incident escalation"]),
         skills=["Enterprise Knowledge & RAG"], tools=(["Outil de tickets", "Messagerie"], ["Ticketing tool", "Email"]),
         collab=["victor", "nathan", "noemie"]),
    dict(id="raphael", name="RAPHAËL", hue=265, status="soon",
         role=("Tech lead IA", "AI Technical Lead"), quote=None,
         desc=("Raphaël supervise la technique : revues de code, architecture logicielle, standards de développement et optimisation des performances.",
               "Raphaël supervises engineering: code reviews, software architecture, development standards and performance optimisation."),
         caps=(["Supervision technique", "Revues de code", "Architecture logicielle", "Standards de développement", "Analyse technique", "Optimisation des performances", "Coordination technique"],
               ["Technical supervision", "Code reviews", "Software architecture", "Development standards", "Technical analysis", "Performance optimisation", "Technical coordination"]),
         skills=["AI Test Engineering", "DevOps & Infrastructure Intelligence"], tools=(["Dépôt de code (revue)", "CI"], ["Code repository (review)", "CI"]),
         collab=["victor", "samantha", "rodolphe", "nathalie"]),
    dict(id="samantha", name="SAMANTHA", hue=300, status="soon",
         role=("Développeuse IA principale", "Principal AI Developer"), quote=None,
         desc=("Samantha développe : backend et frontend, API, intégrations IA, agents, tests et documentation. Aucun déploiement en production sans validation.",
               "Samantha builds: backend and frontend, APIs, AI integrations, agents, tests and documentation. No production deployment without approval."),
         caps=(["Développement backend et frontend", "Ingénierie d'API", "Intégrations IA", "Développement d'agents", "Génération de code", "Tests logiciels", "Refactoring", "Documentation technique"],
               ["Backend and frontend development", "API engineering", "AI integrations", "Agent development", "Code generation", "Software testing", "Refactoring", "Technical documentation"]),
         skills=["AI Test Engineering", "Intelligent SQL & Database Assistant", "Business Process Automation"], tools=(["Dépôt de code (branche)", "Environnement de test"], ["Code repository (branch)", "Test environment"]),
         collab=["victor", "raphael", "rodolphe"]),
    dict(id="clara", name="CLARA", hue=175, status="soon",
         role=("Analyste de données IA", "AI Data Analyst"), quote=None,
         desc=("Clara analyse les données, construit des indicateurs et met en évidence les tendances utiles à la décision.",
               "Clara analyses data, builds indicators and surfaces trends that support decisions."),
         caps=(["Analyse de données", "Indicateurs et tableaux de bord", "Détection de tendances", "Requêtes SQL"], ["Data analysis", "KPIs and dashboards", "Trend detection", "SQL queries"]),
         skills=["Intelligent SQL & Database Assistant", "AI Cost Forecasting"], tools=(["Base de données (lecture)", "Tableaux de bord"], ["Database (read)", "Dashboards"]),
         collab=["victor", "adam", "elias"]),
    dict(id="elias", name="ELIAS", hue=10, status="soon",
         role=("Stratège marketing & GEO IA", "AI Marketing & GEO Strategist"), quote=None,
         desc=("Elias travaille la visibilité : SEO, GEO (visibilité dans les moteurs de réponse IA), contenus et positionnement.",
               "Elias works on visibility: SEO, GEO (visibility in AI answer engines), content and positioning."),
         caps=(["Stratégie SEO et GEO", "Plans de contenu", "Analyse de positionnement", "Veille concurrentielle"], ["SEO and GEO strategy", "Content plans", "Positioning analysis", "Competitive monitoring"]),
         skills=["Enterprise Knowledge & RAG"], tools=(["GrowthAI", "Outils d'analyse web", "CMS (brouillons)"], ["GrowthAI", "Web analytics", "CMS (drafts)"]),
         collab=["victor", "clara", "noemie"]),
    dict(id="maya", name="MAYA", hue=350, status="soon",
         role=("Assistante RH IA", "AI Human Resources Assistant"), quote=None,
         desc=("Maya assiste les équipes RH : information des collaborateurs, organisation des processus et préparation des documents.",
               "Maya supports HR teams: employee information, process organisation and document preparation."),
         caps=(["Réponses aux questions RH courantes", "Organisation des processus RH", "Préparation de documents", "Suivi des demandes"], ["Answers to common HR questions", "HR process organisation", "Document preparation", "Request tracking"]),
         skills=["Enterprise Knowledge & RAG", "Business Process Automation"], tools=(["Base de connaissances RH"], ["HR knowledge base"]),
         collab=["victor", "noemie"]),
    dict(id="adam", name="ADAM", hue=95, status="soon",
         role=("Analyste financier IA", "AI Financial Analyst"), quote=None,
         desc=("Adam analyse les données financières, prépare des prévisions et suit les budgets, y compris les dépenses liées à l'IA.",
               "Adam analyses financial data, prepares forecasts and tracks budgets, including AI spending."),
         caps=(["Analyse financière", "Prévisions budgétaires", "Suivi des coûts", "Rapports financiers"], ["Financial analysis", "Budget forecasting", "Cost tracking", "Financial reports"]),
         skills=["AI Budget Guardian", "AI Cost Forecasting", "AI Provider Performance Analyst"], tools=(["Données comptables (lecture)", "Tableaux de bord"], ["Accounting data (read)", "Dashboards"]),
         collab=["victor", "clara"]),
    dict(id="ines", name="INÈS", hue=55, status="soon",
         role=("Knowledge manager IA", "AI Knowledge Manager"), quote=None,
         desc=("Inès organise la connaissance de l'entreprise : documents, bases de connaissances, recherche intelligente et RAG.",
               "Inès organises company knowledge: documents, knowledge bases, intelligent search and RAG."),
         caps=(["Organisation de la connaissance", "Recherche intelligente", "RAG d'entreprise", "Qualité documentaire"], ["Knowledge organisation", "Intelligent search", "Enterprise RAG", "Document quality"]),
         skills=["Enterprise Knowledge & RAG", "Intelligent Document Processing", "Intelligent Context Manager"], tools=(["DOCYRA AI (à venir)", "Base vectorielle"], ["DOCYRA AI (coming soon)", "Vector database"]),
         collab=["victor", "noemie", "romain"]),
]
STATUS_LABEL = {
    "available": ("Disponible — accueil du site", "Available — site concierge"),
    "busy": ("Occupé", "Busy"), "offline": ("Hors ligne", "Offline"), "soon": ("Bientôt disponible", "Coming soon"),
}


def portrait(a):
    """Original abstract AI portrait (bust + visor), deterministic per agent."""
    h = a["hue"]; seed = sum(ord(c) for c in a["id"])
    v = seed % 3; ant = seed % 2; pat = seed % 4
    c1, c2, c3 = f"hsl({h},55%,58%)", f"hsl({(h+30)%360},45%,22%)", f"hsl({h},70%,72%)"
    gid = "g" + a["id"]
    visor = [
        '<rect x="44" y="50" width="52" height="12" rx="6" fill="url(#v%s)"/>' % gid,
        '<path d="M44 52 Q70 44 96 52 L96 60 Q70 66 44 60Z" fill="url(#v%s)"/>' % gid,
        '<circle cx="58" cy="56" r="6" fill="url(#v%s)"/><circle cx="82" cy="56" r="6" fill="url(#v%s)"/>' % (gid, gid),
    ][v]
    antenna = '<line x1="70" y1="26" x2="70" y2="14" stroke="%s" stroke-width="2"/><circle cx="70" cy="12" r="3.5" fill="%s"/>' % (c1, c3) if ant else \
              '<path d="M50 32 L44 20 M90 32 L96 20" stroke="%s" stroke-width="2" stroke-linecap="round"/>' % c1
    dots = "".join('<circle cx="%.1f" cy="%.1f" r="1.4" fill="%s" opacity=".7"/>' % (70 + 30 * math.cos(k * 0.7 + pat), 118 + 8 * math.sin(k * 1.3 + pat), c3) for k in range(6))
    initial = H.escape(a["name"][0])
    return f'''<svg viewBox="0 0 140 140" role="img" aria-label="Portrait IA de {H.escape(a["name"].title())}" xmlns="http://www.w3.org/2000/svg">
<defs><radialGradient id="b{gid}" cx="50%" cy="35%" r="70%"><stop offset="0" stop-color="{c2}"/><stop offset="1" stop-color="#071218"/></radialGradient>
<linearGradient id="v{gid}" x1="0" x2="1"><stop offset="0" stop-color="{c3}"/><stop offset="1" stop-color="{c1}"/></linearGradient></defs>
<circle cx="70" cy="70" r="68" fill="url(#b{gid})" stroke="{c1}" stroke-opacity=".55" stroke-width="1.5"/>
<path d="M28 132 Q32 98 70 96 Q108 98 112 132" fill="#0E212B" stroke="{c1}" stroke-width="1.6"/>
{dots}
<rect x="40" y="28" width="60" height="58" rx="22" fill="#0E212B" stroke="{c1}" stroke-width="2"/>
{antenna}{visor}
<path d="M58 74 Q70 80 82 74" stroke="{c1}" stroke-width="1.6" fill="none" stroke-linecap="round"/>
<circle cx="112" cy="112" r="13" fill="#0A1620" stroke="{c3}" stroke-width="1.4"/><text x="112" y="117" text-anchor="middle" font-family="Georgia,serif" font-size="13" fill="{c3}">{initial}</text>
</svg>'''
