"""Page « Notre fondateur » (notre-fondateur.html).

Sources : aboutme.html (parcours) et déclarations du fondateur du 29/11/2026
(18 ans d'expérience ; certifications Azure, AWS, Microsoft Copilot / agentic AI et Claude obtenues).
Pour ajouter un lien de vérification (Credly, Microsoft Learn, AWS), renseigner `verify`.
"""

FOUNDER = {
    "name": "Yassine El Hif",
    "title": "Fondateur de ZirconAI — architecte de solutions ECM & IA",
    "years": 18,
}

# (catégorie, intitulé officiel, émetteur, niveau, ce que la certification atteste, date d'obtention, lien de vérification)
CERTS = [
    ("ia", "Claude Certified Architect – Professional", "Anthropic", "Professional",
     "Conception et pilotage de déploiements Claude à l'échelle de l'entreprise : architecture d'intégration, gouvernance, évaluation.", None, None),
    ("ia", "Claude Certified Architect – Foundations", "Anthropic", "Foundations",
     "Conception de systèmes en production avec Claude : Claude Code, Agent SDK, API Claude et MCP.", None, None),
    ("ia", "Microsoft Certified: Agentic AI Business Solutions Architect (AB-100)", "Microsoft", "Expert",
     "Architecture de solutions métier agentiques avec Microsoft Copilot, Copilot Studio, Microsoft Foundry, Power Platform et Dynamics 365.", None, None),
    ("ia", "AWS Certified Generative AI Developer – Professional", "Amazon Web Services", "Professional",
     "Conception et déploiement de solutions d'IA générative prêtes pour la production sur AWS, notamment avec Amazon Bedrock.", None, None),
    ("cloud", "Microsoft Certified: Azure Solutions Architect Expert (AZ-305)", "Microsoft", "Expert",
     "Conception de solutions cloud et hybrides sur Azure : identité, gouvernance, données, continuité d'activité et infrastructure.", None, None),
    ("cloud", "AWS Certified Solutions Architect – Professional", "Amazon Web Services", "Professional",
     "Architecture d'applications complexes dans des environnements AWS multi-comptes, à grande échelle.", None, None),
]
CERT_CATS = [("ia", "Intelligence artificielle"), ("cloud", "Cloud — Azure & AWS")]

ROLES = [
    ("Développeur principal",
     "Conception de solutions .NET intégrées à SharePoint, connecteurs API vers SAP et des solutions tierces, développement sur des plateformes GED / ECM, puis architecture de solutions SaaS multi-tenant."),
    ("Responsable technique du support",
     "Responsable du support de niveau 3 et de la TMA : sept ans de continuité de service chez Laboratoires Medis, puis Tech Lead et responsable du support N3 de 2022 à 2025 sur des solutions déployées dans 34 pays."),
    ("Expert en transformation digitale et en IA",
     "Dématérialisation, GED, workflows et case management, migrations vers le cloud et le SaaS, puis intégration et orchestration de modèles d'IA, dont Google Gemini, dans les processus métier."),
]

TIMELINE = [
    ("Aujourd'hui", "Fondateur de ZirconAI", "Produits SaaS intelligents, agents IA, AI Skills et accompagnement des entreprises dans leur transformation IA."),
    ("2018 — aujourd'hui", "Architecte solutions ECM & IA — Tech Lead · Partitio (groupe Konica Minolta)",
     "Architecture de solutions de gestion de contenus déployées sur 34 instances pays ; Tech Lead et responsable du support N3 (2022 – 2025) ; intégration de l'IA dans les processus métier ; migrations vers Azure et le SaaS."),
    ("2017 — 2018", "Expert technique SharePoint & Office 365 · Adservio",
     "Portails SharePoint, gouvernance documentaire Microsoft 365 et portail client bancaire de facturation électronique."),
    ("2011 — 2017", "Expert SharePoint & responsable support N3 · Laboratoires Medis",
     "Solutions SharePoint 2010/2013 et .NET, connecteurs SAP, migration SharePoint multi-pays, GED et suivi QHSE."),
]

KNOWS = ["Architecture IA", "Agents IA", "Claude", "Microsoft Copilot", "Azure", "AWS", "Amazon Bedrock", "Transformation digitale",
         "GED / ECM", "SharePoint", "Power Platform", "Support N3", "Architecture SaaS"]


def build_founder_page(g):
    e, page, section, hero, card, grid, btns, cta_band = g["e"], g["page"], g["section"], g["hero"], g["card"], g["grid"], g["btns"], g["cta_band"]
    BASE = g["BASE"]
    F = FOUNDER
    url = BASE + "notre-fondateur.html"
    fmt = lambda d: "/".join(reversed(d.split("-")))

    body = hero("Notre fondateur", f"{F['name']}, fondateur de ZirconAI",
                f"{F['years']} ans d'expérience comme développeur principal, responsable technique du support et expert en transformation digitale et en "
                "intelligence artificielle. Certifié architecte sur Claude, Microsoft Copilot, Azure et AWS.",
                [("Parler de votre projet", "contact.html?interet=AI%20Transformation"), ("CV détaillé", "aboutme.html")],
                crumbs=[("Accueil", "index.html"), ("À propos", "apropos.html"), ("Notre fondateur", None)])
    n_cert = len(CERTS)
    kpis = [(f"{F['years']} ans", "d'expérience technique"), ("34", "instances pays pilotées"), (str(n_cert), "certifications officielles"), ("3 ans", "Tech Lead & responsable support N3")]
    body += section("En bref", "Un parcours construit sur le terrain",
                    '<div class="zc-kpis zc-kpis-static">' + "".join(f'<div class="zc-kpi"><b>{e(v)}</b><span>{e(l)}</span></div>' for v, l in kpis) + "</div>")
    body += section("Expertises", "Trois métiers réunis", grid([card(t, d, kicker=f"0{i + 1}") for i, (t, d) in enumerate(ROLES)], "cols-3"), alt=True)

    groups = ""
    for k, lab in CERT_CATS:
        cards = []
        for cat, name, issuer, level, what, date, verify in CERTS:
            if cat != k:
                continue
            extra = f'<p class="zc-cert-meta">{e(issuer)} · niveau {e(level)}{(" · obtenue le " + fmt(date)) if date else ""}</p>'
            if verify:
                extra += f'<a class="zc-more" href="{e(verify)}" rel="noopener" target="_blank">Vérifier la certification →</a>'
            cards.append(card(name, what, badge=("st-integrated", "Certifié"), extra=extra))
        groups += f'<h3 class="zc-capgroup-h">{e(lab)}</h3><div class="zc-grid cols-3" style="margin-bottom:30px">{"".join(cards)}</div>'
    body += section("Certifications", "Les plus hautes certifications en IA et en cloud", groups, sid="certifications",
                    intro="Architecte certifié sur les principales plateformes d'IA et de cloud du marché : Anthropic (Claude), Microsoft (Copilot, Azure) et Amazon Web Services.")

    tl = "".join(f'<li><span class="zc-kicker">{e(d)}</span><b>{e(t)}</b><p>{e(x)}</p></li>' for d, t, x in TIMELINE)
    body += section("Parcours", "De l'expertise SharePoint à l'architecture des systèmes IA", f'<ol class="zc-timeline">{tl}</ol>', alt=True)
    body += section("Domaines de compétence", "Technologies maîtrisées", '<ul class="zc-feats">' + "".join(f"<li>{e(x)}</li>" for x in KNOWS) + "</ul>")
    body += cta_band("fr", "Échangez directement avec le fondateur",
                     "Un projet d'IA, d'agents, de migration ou de transformation digitale ? Parlons de vos enjeux.")
    body = '<link rel="stylesheet" href="assets/zc-success.css?v=3"/>\n' + body

    person = {"@type": "Person", "@id": url + "#person", "name": F["name"], "jobTitle": "Fondateur de ZirconAI",
              "worksFor": {"@id": BASE + "#organization", "@type": "Organization", "name": "ZirconAI"}, "url": url,
              "knowsAbout": KNOWS, "description": f"{F['years']} ans d'expérience comme développeur principal, responsable technique du support et expert en transformation digitale et en IA.",
              "hasCredential": [{"@type": "EducationalOccupationalCredential", "name": name, "credentialCategory": "certification",
                                 "recognizedBy": {"@type": "Organization", "name": issuer}, **({"dateCreated": date} if date else {}), **({"url": verify} if verify else {})}
                                for _, name, issuer, _, _, date, verify in CERTS]}
    prof = {"@context": "https://schema.org", "@type": "ProfilePage", "url": url, "name": f"{F['name']}, fondateur de ZirconAI", "inLanguage": "fr-FR", "mainEntity": person}
    return page("notre-fondateur.html", "fr", "Notre fondateur, Yassine El Hif | ZirconAI",
                f"{F['name']}, fondateur de ZirconAI : {F['years']} ans d'expérience, certifié Claude, Copilot, Azure et AWS.",
                body, [("Accueil", "index.html"), ("À propos", "apropos.html"), ("Notre fondateur", "notre-fondateur.html")], [prof], active="about")
