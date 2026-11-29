"""Rubrique « Nos réalisations » : success stories, entreprises accompagnées, témoignages,
matrice AI Skills, ROI (avec simulateur) et études de cas.

Appelé par v2_build.py (build_success_pages(globals())). Le contenu vient de success_data.py :
rien n'est publié sans statut « publie », et aucun client, chiffre ou témoignage n'est inventé.
"""
import re
import json
from success_data import (COMPANIES, TESTIMONIALS, CASE_STUDIES, ROI_RECORDS, CASE_SECTIONS, NATURES, GAIN_TYPES,
                          EDITORIAL_STATUS, PUBLIC, COUNTABLE, DECLARED_COMPANIES, LAST_REVIEW, AI_CAPABILITIES, CAP_STATUS,
                          CAP_MATURITY, CAP_CATS, PRODUCT_LINKS, SIM_DEFAULTS, CAP_DELIVERIES, INTERNAL_PROJECTS)

# fichier généré -> URL propre (réécriture interne dans .htaccess et _redirects)
CLEAN = {
    "success-stories.html": "success-stories",
    "success-stories-14-companies.html": "success-stories/14-companies",
    "temoignages.html": "temoignages",
    "ai-business-roi.html": "ai-business-roi",
    "case-studies.html": "case-studies",
}
ASSETS = '<link rel="stylesheet" href="assets/zc-success.css?v=4"/><script defer src="assets/zc-success.js?v=3"></script>\n'
MAILTO_TEMOIGNAGE = "mailto:ContactAI@zirconai.fr?subject=T%C3%A9moignage%20client%20ZirconAI"


def stats():
    pub_companies = [c for c in COMPANIES if c["status"] in PUBLIC]
    verified = [c for c in COMPANIES if c["engagement_verified"] and c["status"] in COUNTABLE]
    pub_testi = [t for t in TESTIMONIALS if t["status"] in PUBLIC and t.get("consent_ref")]
    pub_cases = [c for c in CASE_STUDIES if c["status"] in PUBLIC]
    pub_roi = [r for r in ROI_RECORDS if r["status"] in PUBLIC]
    return dict(companies=pub_companies, verified=len(verified), testimonials=pub_testi, cases=pub_cases, roi=pub_roi)


def build_success_pages(g):
    e, page, section, hero, card, grid, btns, faq, faq_ld, cta_band, crumbs_ld = (
        g["e"], g["page"], g["section"], g["hero"], g["card"], g["grid"], g["btns"], g["faq"], g["faq_ld"], g["cta_band"], g["crumbs_ld"])
    BASE, ROOT, PRODUCTS, PSTATUS, SKILLS, COST_SKILLS = g["BASE"], g["ROOT"], g["PRODUCTS"], g["PSTATUS"], g["SKILLS"], g["COST_SKILLS"]
    S = stats()
    n_ver = S["verified"]
    HOME = ("Accueil", "index.html")
    HUB = ("Nos réalisations", "success-stories")
    caps = {c[0]: c for c in AI_CAPABILITIES}
    org_ref = {"@id": BASE + "#organization", "@type": "Organization", "name": "ZirconAI Technology"}

    def finalize(fname, noindex=False):
        """URL canonique propre, liens absolus depuis la racine (la page peut être servie sous /success-stories/…)."""
        p = ROOT / fname
        s = p.read_text(encoding="utf-8")
        url = BASE + CLEAN[fname]
        s = re.sub(r'<link href="[^"]*" rel="canonical"/>', f'<link href="{url}" rel="canonical"/>', s, count=1)
        s = re.sub(r'<meta content="[^"]*" property="og:url"/>', f'<meta content="{url}" property="og:url"/>', s, count=1)
        s = re.sub(r'(\s(?:href|src))="(?!https?:|/|#|mailto:|tel:|data:|javascript:)([^"]+)"', r'\1="/\2"', s)
        if noindex:
            s = re.sub(r'<meta content="[^"]*" name="robots"/>', '<meta content="noindex, follow" name="robots"/>', s, count=1)
        p.write_text(s, encoding="utf-8")

    def badge(cls, txt):
        return f'<span class="zc-badge {cls}">{e(txt)}</span>'

    def empty(title, text, ctas=None):
        return f'<div class="zc-empty"><h3>{e(title)}</h3><p>{e(text)}</p>{btns(ctas) if ctas else ""}</div>'

    def ul(items):
        return "<ul>" + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"

    def results(items, label):
        if not items:
            return ""
        rows = "".join(f'<li>{e(r["text"])} <span class="zc-gain {e(r["type"])}">{e(GAIN_TYPES[r["type"]].split(" — ")[0])}</span>'
                       f'{(" <small>Source : " + e(r["source"]) + "</small>") if r.get("source") else ""}</li>' for r in items)
        return f"<h4>{e(label)}</h4><ul>{rows}</ul>"

    def company_label(c):
        return c["name"] if (c["name"] and c["name_authorized"]) else c["label"]

    def company_card(c):
        sector = c["sector"] if c["sector_confirmed"] and c["sector"] else "Secteur non communiqué"
        parts = [f'<span class="zc-kicker">{e(sector)}</span><h3>{e(company_label(c))}</h3>']
        if c["nature"]:
            parts.append(badge("st-compatible", NATURES[c["nature"]][0]))
        for key, lab in [("problem", "Problématique métier"), ("before", "Situation avant intervention"), ("objective", "Objectif de transformation")]:
            if c[key]:
                parts.append(f"<h4>{lab}</h4><p>{e(c[key])}</p>")
        if c["skills"]:
            parts.append("<h4>Compétences IA mobilisées</h4>" + ul([caps[s][2] for s in c["skills"] if s in caps]))
        for key, lab in [("solutions", "Solutions développées"), ("technologies", "Technologies utilisées"), ("deliverables", "Skills et workflows livrés")]:
            if c[key]:
                parts.append(f"<h4>{lab}</h4>" + ul(c[key]))
        parts.append(results(c["results_operational"], "Résultats opérationnels"))
        if c["results_authorized"]:
            parts.append(results(c["results_economic"], "Résultats économiques"))
            parts.append(results(c["productivity"], "Gains de productivité"))
        if len([x for x in parts if x]) == 1:
            parts.append('<p class="zc-pending">Fiche détaillée en cours de documentation : problématique, solution livrée, technologies et résultats seront ajoutés après validation.</p>')
        if c["testimonial_id"]:
            parts.append('<a class="zc-more" href="temoignages">Lire le témoignage →</a>')
        if c["case_study_id"]:
            parts.append(f'<a class="zc-more" href="case-studies#{e(c["case_study_id"])}">Étude de cas →</a>')
        cats = " ".join(["all"] + ([re.sub(r"\W+", "-", c["sector"].lower())] if c["sector_confirmed"] and c["sector"] else []) + c["skills"])
        return f'<article class="zc-card zc-real" id="{e(c["id"])}" data-cat="{e(cats)}">{"".join(parts)}</article>'

    def testimonial_card(t):
        comp = next((c for c in COMPANIES if c["id"] == t["company_id"]), None)
        who = t["author_name"] if (t.get("author_name") and t.get("name_authorized")) else t.get("author_role", "")
        org = company_label(comp) if comp else ""
        return (f'<figure class="zc-card zc-quote"><blockquote>« {e(t["quote"])} »</blockquote>'
                f'<figcaption><b>{e(who)}</b>{(" — " + e(org)) if org else ""}<small>Propos recueillis le {e(t["collected_on"])}, publiés avec autorisation.</small></figcaption></figure>')

    def case_article(c):
        sec = "".join(f'<h4>{e(lab)}</h4><p>{e(c["sections"][k])}</p>' for k, lab in CASE_SECTIONS if c["sections"].get(k))
        return (f'<article class="zc-card zc-case" id="{e(c["id"])}">{badge("st-compatible", NATURES[c["nature"]][0])}'
                f'<h3>{e(c["title"])}</h3>{sec}</article>')

    def product_rows():
        rows = []
        for key in ("tower", "growth", "control", "migration", "docyra", "academy"):
            p = PRODUCTS[key]
            need, cap_ids = PRODUCT_LINKS[key]
            st = p["release"][0] if p.get("release") else PSTATUS[p["status"]][0]
            cls = "st-available" if p["status"] == "available" else "st-soon"
            feats = [f[0] for grp in p.get("groups", [])[:2] for f in grp[1][:2]]
            skl = ", ".join(caps[c][2] for c in cap_ids) or "—"
            rows.append(f'<tr><th scope="row"><a href="{p["fr_slug"]}">{e(p["name"])}</a></th><td>{badge(cls, st)}</td><td>{e(need)}</td>'
                        f'<td>{e(", ".join(feats))}</td><td>{e(skl)}</td></tr>')
        return ('<div class="zc-table-wrap"><table class="zc-table"><thead><tr><th scope="col">Produit</th><th scope="col">Statut public</th><th scope="col">Besoin métier</th>'
                '<th scope="col">Fonctionnalités annoncées</th><th scope="col">AI Skills associées</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>"
                '<p class="zc-note">Statuts repris des pages produit. Seuls Smart Tower et GrowthAI sont disponibles aujourd\'hui ; les autres produits sont en bêta ou à venir. '
                "Aucune réalisation client n'est attribuée à un produit sans fiche validée.</p>")

    def natures_grid():
        return grid([card(t, d, kicker=f"0{i + 1}") for i, (k, (t, d)) in enumerate(NATURES.items())])

    def kpis():
        n_skills = len(SKILLS) + len(COST_SKILLS)
        n_avail = sum(1 for p in PRODUCTS.values() if p["status"] == "available")
        items = [
            (str(n_avail), "produits SaaS disponibles", "Smart Tower, GrowthAI", "produits.html"),
            (str(n_skills), "AI Skills dans la galerie", "avec statut public", "ai-skills.html#galerie"),
            (str(len(AI_CAPABILITIES)), "compétences IA documentées", "statut et preuves", "ai-skills.html#matrice"),
            (str(len(S["cases"])), "études de cas clients publiées", "documentation en cours" if not S["cases"] else "validées", "case-studies"),
            (str(len(S["testimonials"])), "témoignages clients publiés", "collecte en cours" if not S["testimonials"] else "avec autorisation", "temoignages"),
        ]
        return ('<div class="zc-kpis zc-kpis-static">' + "".join(
            f'<a class="zc-kpi" href="{u}"><b>{e(v)}</b><span>{e(l)}</span><i>{e(sub)}</i></a>' for v, l, sub, u in items) + "</div>"
                f'<p class="zc-note">Indicateurs vérifiables sur ce site, mis à jour à chaque publication (dernière revue : {LAST_REVIEW}). Aucun compteur animé, aucune statistique estimée.</p>')

    built = []

    # ============================================================ /success-stories
    h1 = (f"Nos réalisations — {n_ver} entreprises accompagnées dans leur transformation IA" if n_ver
          else "Nos réalisations — les transformations IA accompagnées par ZirconAI")
    body = ASSETS + hero("Nos réalisations", h1,
                         "Des transformations concrètes, des compétences opérationnelles et des résultats mesurables grâce à l'intelligence artificielle. "
                         "Chaque réalisation publiée ici est documentée, validée et autorisée par le client.",
                         [("Voir les entreprises accompagnées", "success-stories/14-companies"), ("Simuler le ROI de votre projet", "ai-business-roi")],
                         crumbs=[HOME, ("Nos réalisations", None)])
    body += section("Indicateurs clés", "Ce que nous pouvons démontrer aujourd'hui", kpis())
    if S["companies"]:
        reals = grid([company_card(c) for c in S["companies"][:6]], "cols-3") + btns([("Toutes les fiches", "success-stories/14-companies")])
    else:
        reals = empty("Fiches de réalisation en cours de documentation",
                      "Les fiches des entreprises accompagnées sont en cours de rédaction et de validation avec chaque client. Elles seront publiées avec leur accord : "
                      "problématique initiale, solution IA, compétences mobilisées, technologies, fonctionnalités livrées et résultats mesurés.",
                      [("Comment nous documentons", "success-stories/14-companies#methode")])
    body += section("Réalisations", "Entreprises accompagnées", reals, sid="realisations", alt=True,
                    intro="Problématiques initiales, solutions implémentées, compétences et technologies mobilisées, résultats et bénéfices économiques.")
    body += section("Nature des réalisations", "Conseil, développement spécifique ou produit SaaS",
                    natures_grid(), intro="Chaque réalisation précise sa nature, pour ne jamais attribuer à un produit un résultat obtenu dans un autre cadre.")
    body += section("Écosystème ZirconAI", "Les produits et les AI Skills qui portent nos réalisations", product_rows(), alt=True, sid="produits")
    rub = [("Entreprises accompagnées", "Fiches individuelles, anonymisées si nécessaire, avec les seules informations vérifiées.", "success-stories/14-companies"),
           ("Études de cas", "Douze étapes, du contexte métier aux résultats économiques.", "case-studies"),
           ("Témoignages", "Dirigeants, équipes techniques, utilisateurs métiers — propos réels et autorisés.", "temoignages"),
           ("AI Skills livrées", f"{len(AI_CAPABILITIES)} compétences IA avec statut, maturité et preuves.", "ai-skills.html#matrice"),
           ("Rentabilité & ROI", "Méthode de calcul et simulateur interactif.", "ai-business-roi"),
           ("Success stories mondiales", "Analyses indépendantes d'adoptions publiques (non-clients).", "etudes-de-cas.html")]
    body += section("Explorer la rubrique", "Tout ce qui démontre notre valeur", grid([card(t, d, href=u, more="Ouvrir") for t, d, u in rub], "cols-3"))
    named = [f"{company_label(c)}" + (f" ({c['sector'].lower()})" if c["sector_confirmed"] and c["sector"] else "") for c in S["companies"] if c["name_authorized"]]
    hub_qa = []
    if named:
        hub_qa.append(("Quelles entreprises ZirconAI a-t-elle accompagnées ?",
                       "ZirconAI a notamment accompagné " + ", ".join(named[:-1]) + (" et " + named[-1] if len(named) > 1 else named[0]) +
                       " dans leur transformation par l'intelligence artificielle. Les fiches détaillées de chaque réalisation sont publiées au fur et à mesure de leur validation par les clients."))
    hub_qa += [("Quels types de projets d'intelligence artificielle ZirconAI réalise-t-elle ?",
                "Trois types de réalisations : des prestations de conseil (stratégie et architecture IA), des développements spécifiques (agents IA, AI Skills, workflows et intégrations) et la mise à disposition de ses produits SaaS, dont Smart Tower (gestion de projet IA) et GrowthAI (SEO, GEO et prospection)."),
               ("Comment ZirconAI mesure-t-elle les résultats d'un projet IA ?",
                "Chaque résultat est qualifié de constaté, estimé, potentiel ou objectif, avec sa source et sa période. Le ROI se calcule ainsi : gain annuel net divisé par l'investissement initial ; un simulateur ROI gratuit est disponible sur /ai-business-roi.")]
    body += faq(hub_qa, "fr")
    body += cta_band("fr", "Votre transformation pourrait être la prochaine réalisation",
                     "Parlez-nous de votre problématique : nous cadrons la solution, mesurons la situation de départ et suivons les résultats avec vous.")
    cp = {"@context": "https://schema.org", "@type": "CollectionPage", "name": h1, "url": BASE + "success-stories", "inLanguage": "fr-FR",
          "about": org_ref, "dateModified": LAST_REVIEW,
          "hasPart": [{"@type": "WebPage", "name": t, "url": BASE + u} for t, _, u in rub]}
    svc = {"@context": "https://schema.org", "@type": "Service", "name": "Accompagnement à la transformation IA des entreprises", "provider": org_ref,
           "serviceType": ["Stratégie IA", "Architecture IA", "Agents IA", "AI Skills", "Automatisation", "Mesure du ROI de l'IA"], "areaServed": ["France", "Europe", "Tunisie", "Maghreb"],
           "url": BASE + "success-stories"}
    built.append(page("success-stories.html", "fr", "Nos réalisations — transformations IA accompagnées | ZirconAI",
                      "Réalisations ZirconAI : entreprises accompagnées, solutions IA livrées, AI Skills, études de cas, témoignages et ROI mesuré.",
                      body, [HOME, HUB], [cp, svc, faq_ld(hub_qa)], active="realisations"))
    finalize("success-stories.html")

    # ============================================================ /success-stories/14-companies
    h1 = (f"{n_ver} entreprises accompagnées dans leur transformation par l'intelligence artificielle" if n_ver
          else "Entreprises accompagnées dans leur transformation par l'intelligence artificielle")
    body = ASSETS + hero("Entreprises accompagnées", h1,
                         "Une fiche par entreprise : secteur, problématique, situation de départ, objectif, compétences IA, solutions, technologies, livrables et résultats. "
                         "Les fiches sont anonymisées lorsque le client le demande, et seules les informations vérifiées sont affichées.",
                         [("Simuler le ROI de votre projet", "ai-business-roi")], crumbs=[HOME, HUB, ("Entreprises accompagnées", None)])
    if S["companies"]:
        sectors = sorted({c["sector"] for c in S["companies"] if c["sector_confirmed"] and c["sector"]})
        used = [s for s in caps if any(s in c["skills"] for c in S["companies"])]
        filt = ""
        if sectors:
            filt += '<div class="zc-filter" data-target="#zc-reals" role="group" aria-label="Filtrer par secteur"><button type="button" data-filter="all" aria-pressed="true">Tous les secteurs</button>' + "".join(
                f'<button type="button" data-filter="{e(re.sub(chr(92) + "W+", "-", s.lower()))}" aria-pressed="false">{e(s)}</button>' for s in sectors) + "</div>"
        if used:
            filt += '<div class="zc-filter" data-target="#zc-reals" role="group" aria-label="Filtrer par compétence IA"><button type="button" data-filter="all" aria-pressed="true">Toutes les compétences</button>' + "".join(
                f'<button type="button" data-filter="{s}" aria-pressed="false">{e(caps[s][2])}</button>' for s in used) + "</div>"
        inner = filt + f'<div class="zc-grid cols-3" id="zc-reals">{"".join(company_card(c) for c in S["companies"])}</div>'
    else:
        inner = empty("Aucune fiche publiée pour le moment",
                      "Les fiches sont en cours de documentation et de validation avec les entreprises concernées. Nous ne publions ni nom, ni secteur, ni résultat "
                      "sans justificatif et sans accord écrit du client.",
                      [("Vous êtes client ? Contribuez à votre fiche", MAILTO_TEMOIGNAGE)])
    body += section("Fiches de réalisation", "Les entreprises accompagnées", inner)
    fields = ["Secteur d'activité (s'il est confirmé)", "Problématique métier", "Situation avant intervention", "Objectif de transformation", "Compétences IA mobilisées",
              "Solutions développées", "Technologies utilisées", "Skills et workflows livrés", "Résultats opérationnels", "Résultats économiques (constatés, estimés ou objectifs)",
              "Gains de productivité", "Témoignage client, s'il est autorisé"]
    rules = [("Justificatif d'accompagnement", "Chaque entreprise comptée repose sur une preuve interne (contrat, bon de commande ou facture), jamais publiée."),
             ("Accord écrit du client", "Le nom, le logo, les résultats chiffrés et le témoignage font chacun l'objet d'une autorisation distincte."),
             ("Anonymisation par défaut", "Sans accord, la fiche s'affiche sous la forme « Entreprise 01 », sans secteur s'il n'est pas confirmé."),
             ("Résultats qualifiés", "Chaque chiffre précise s'il est constaté, estimé, potentiel ou un objectif, avec sa source et sa période.")]
    body += section("Méthode", "Comment une fiche est documentée", '<ul class="zc-feats">' + "".join(f"<li>{e(f)}</li>" for f in fields) + "</ul>" +
                    '<div class="zc-grid" style="margin-top:26px">' + "".join(card(t, d) for t, d in rules) + "</div>", sid="methode", alt=True)
    body += cta_band("fr")
    il = {"@context": "https://schema.org", "@type": "CollectionPage", "name": h1, "url": BASE + CLEAN["success-stories-14-companies.html"], "inLanguage": "fr-FR",
          "about": org_ref, "isPartOf": {"@type": "WebPage", "url": BASE + "success-stories"}, "dateModified": LAST_REVIEW}
    if S["companies"]:
        il["mainEntity"] = {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": company_label(c),
                                                                     "url": BASE + CLEAN["success-stories-14-companies.html"] + "#" + c["id"]} for i, c in enumerate(S["companies"])]}
    built.append(page("success-stories-14-companies.html", "fr", "Entreprises accompagnées en transformation IA | ZirconAI",
                      "Fiches des entreprises accompagnées par ZirconAI : problématique, solution IA, compétences, technologies et résultats vérifiés.",
                      body, [HOME, HUB, ("Entreprises accompagnées", CLEAN["success-stories-14-companies.html"])], [il], active="realisations"))
    finalize("success-stories-14-companies.html", noindex=not S["companies"])

    # ============================================================ /temoignages
    TCATS = [("dirigeant", "Témoignages de dirigeants", ["La problématique initiale", "Les attentes du dirigeant", "L'accompagnement de ZirconAI", "La valeur créée", "L'impact sur l'entreprise"]),
             ("technique", "Témoignages des équipes techniques", ["L'architecture déployée", "Les intégrations réalisées", "Les automatisations livrées", "Les difficultés techniques résolues", "La qualité des solutions"]),
             ("metier", "Témoignages des utilisateurs métiers", ["L'amélioration de leur quotidien", "Le temps économisé", "La réduction des tâches répétitives", "L'amélioration de la qualité du travail", "La facilité d'utilisation des solutions"])]
    body = ASSETS + hero("Témoignages clients", "Ils nous font confiance pour transformer leur activité grâce à l'IA",
                         "Les retours d'expérience des entreprises accompagnées par ZirconAI : dirigeants, équipes techniques et utilisateurs métiers. "
                         "Chaque témoignage est réel, publié mot pour mot et avec l'autorisation écrite de son auteur.",
                         [("Partager votre témoignage", MAILTO_TEMOIGNAGE), ("Questionnaires", "#questionnaires")], crumbs=[HOME, HUB, ("Témoignages", None)])
    for i, (k, t, pts) in enumerate(TCATS):
        items = [x for x in S["testimonials"] if x["category"] == k]
        inner = (grid([testimonial_card(x) for x in items], "cols-3") if items else
                 empty("Aucun témoignage publié dans cette catégorie", "Les premiers retours sont en cours de collecte. Ils seront publiés après validation humaine et accord écrit."))
        inner = f'<p class="zc-intro">Ce que ces témoignages mettent en avant : {e(", ".join(p[0].lower() + p[1:] for p in pts))}.</p>' + inner
        body += section(f"0{i + 1}", t, inner, sid=k, alt=i % 2 == 1)
    rules = ["Uniquement des témoignages réellement recueillis", "Autorisation de publication écrite et archivée", "Sens exact des propos conservé, sans reformulation",
             "Client identifié uniquement avec son accord", "Jamais de faux noms ni de fausses citations", "Jamais une hypothèse présentée comme un résultat acquis",
             "Validation humaine avant toute publication"]
    body += section("Nos règles", "Une charte de publication stricte", '<ul class="zc-feats">' + "".join(f"<li>{e(r)}</li>" for r in rules) + "</ul>")
    Q = {
        "dirigeant": ["Quelle était la situation de votre entreprise avant le projet ?", "Qu'attendiez-vous de ce projet d'IA ?", "Comment s'est déroulé l'accompagnement de ZirconAI ?",
                      "Quelle valeur le projet a-t-il créée ? Disposez-vous d'indicateurs mesurés ?", "Quel impact sur votre organisation, vos équipes ou vos clients ?",
                      "Recommanderiez-vous ZirconAI, et pour quel type de projet ?"],
        "technique": ["Quelle architecture a été déployée ?", "Quels systèmes ont été intégrés (API, applications, données) ?", "Quelles automatisations ont été livrées ?",
                      "Quelles difficultés techniques ont été résolues, et comment ?", "Comment évaluez-vous la qualité, la sécurité et la maintenabilité de la solution ?"],
        "metier": ["Qu'est-ce qui a changé dans votre quotidien ?", "Combien de temps estimez-vous gagner, et sur quelles tâches ?", "Quelles tâches répétitives ont disparu ou diminué ?",
                   "La qualité de votre travail s'est-elle améliorée ? Comment ?", "La solution est-elle simple à utiliser ? Qu'amélioreriez-vous ?"],
    }
    qs = "".join(f'<details class="zc-card"><summary>{e(t.replace("Témoignages", "Questionnaire —").replace("de dirigeants", "dirigeant").replace("des équipes techniques", "équipe technique").replace("des utilisateurs métiers", "utilisateur métier"))}</summary><ol>' +
                 "".join(f"<li>{e(q)}</li>" for q in Q[k]) + "</ol></details>" for k, t, _ in TCATS)
    consent = ["Identité : nom, fonction, entreprise (publication du nom : oui / non)", "Publication du logo : oui / non", "Publication des résultats chiffrés : oui / non",
               "Texte exact validé par l'auteur, daté et signé", "Supports autorisés : site web, documents commerciaux, réseaux sociaux",
               "Durée de l'autorisation et droit de retrait à tout moment par e-mail"]
    steps = ["Entretien de 20 à 30 minutes (visio ou écrit) à partir du questionnaire", "Transcription fidèle, sans reformulation du sens",
             "Relecture et validation du texte par l'auteur", "Signature de l'autorisation de publication", "Validation interne puis publication", "Revue annuelle et retrait sur simple demande"]
    body += section("Collecte des témoignages", "Partagez votre retour d'expérience",
                    '<div class="zc-grid cols-3"><div class="zc-card"><span class="zc-kicker">Processus</span><h3>Six étapes</h3><ol>' + "".join(f"<li>{e(s)}</li>" for s in steps) +
                    '</ol></div><div class="zc-card"><span class="zc-kicker">Autorisation</span><h3>Formulaire de consentement</h3>' + ul(consent) +
                    "</div></div>" + f'<div class="zc-qs" id="questionnaires">{qs}</div>' + btns([("Partager votre témoignage", MAILTO_TEMOIGNAGE)]), alt=True, sid="collecte",
                    intro="Vous avez travaillé avec ZirconAI ? Votre retour nous aide à progresser et aide d'autres entreprises à choisir. Trois questionnaires adaptés à votre rôle.")
    wp = {"@context": "https://schema.org", "@type": "WebPage", "name": "Témoignages clients ZirconAI", "url": BASE + "temoignages", "inLanguage": "fr-FR", "about": org_ref,
          "isPartOf": {"@type": "WebPage", "url": BASE + "success-stories"}, "dateModified": LAST_REVIEW}
    built.append(page("temoignages.html", "fr", "Témoignages clients : transformation IA | ZirconAI",
                      "Retours d'expérience de dirigeants, d'équipes techniques et d'utilisateurs métiers accompagnés par ZirconAI, publiés avec autorisation.",
                      body, [HOME, HUB, ("Témoignages", "temoignages")], [wp], active="realisations"))
    finalize("temoignages.html")

    # ============================================================ /ai-business-roi
    body = ASSETS + hero("Rentabilité de l'IA", "La rentabilité de l'intelligence artificielle — mesurer la valeur réelle de chaque transformation",
                         "ZirconAI mesure la situation de départ, suit les coûts réels de l'IA et calcule le retour sur investissement avec des formules explicites, "
                         "des hypothèses écrites et une distinction nette entre gains constatés, estimés, potentiels et objectifs.",
                         [("Lancer le simulateur", "#simulateur"), ("Demander une étude ROI", "contact.html?interet=AI%20Transformation")],
                         crumbs=[HOME, HUB, ("ROI de l'IA", None)])
    ind = [("Productivité", ["Temps de traitement avant IA", "Temps de traitement après IA", "Nombre d'opérations automatisées", "Heures de travail économisées", "Capacité de traitement supplémentaire"]),
           ("Performance économique", ["Coût opérationnel avant transformation", "Coût opérationnel après transformation", "Coût des infrastructures IA", "Coût des API et des tokens", "Coût de maintenance", "Coût d'implémentation"])]
    body += section("Indicateurs", "Ce que nous mesurons pour chaque réalisation", grid([card(t, items=i) for t, i in ind]),
                    intro="La mesure commence avant le projet : sans situation de départ chiffrée, aucun gain ne peut être qualifié de constaté.")
    formulas = [("Gain annuel net", "Économies annuelles + revenus supplémentaires attribuables à la solution − coûts annuels supplémentaires (API, tokens, infrastructure, maintenance)."),
                ("ROI (%)", "(Gain annuel net ÷ investissement initial) × 100."),
                ("Délai de retour sur investissement", "Investissement initial ÷ gain mensuel net.")]
    body += section("Méthode de calcul", "Trois formules, des hypothèses écrites",
                    '<div class="zc-grid cols-3">' + "".join(f'<div class="zc-card zc-formula"><span class="zc-kicker">Formule</span><h3>{e(t)}</h3><p><code>{e(f)}</code></p></div>' for t, f in formulas) +
                    "</div>" + '<p class="zc-note">Chaque calcul publié précise ses hypothèses, la période étudiée et la liste des coûts inclus (implémentation, API et tokens, infrastructure, maintenance).</p>',
                    alt=True, sid="methode")
    body += section("Qualification des gains", "Quatre niveaux de preuve, jamais confondus",
                    grid([card(v.split(" — ")[0], v.split(" — ")[1][0].upper() + v.split(" — ")[1][1:] + ".", kicker=f"0{i + 1}") for i, v in enumerate(GAIN_TYPES.values())]) +
                    '<p class="zc-note">Nous n\'affichons aucun pourcentage de réduction des coûts ni de gain de productivité sans données justificatives.</p>')
    if S["roi"]:
        rows = "".join(f'<tr><th scope="row">{e(next((company_label(c) for c in COMPANIES if c["id"] == r["company_id"]), r["company_id"]))}</th><td>{e(r["period"])}</td>'
                       f'<td><span class="zc-gain {e(r["gain_type"])}">{e(GAIN_TYPES[r["gain_type"]].split(" — ")[0])}</span></td><td>{e(r["assumptions"])}</td><td>{e(", ".join(r["costs_included"]))}</td></tr>' for r in S["roi"])
        roi_inner = f'<div class="zc-table-wrap"><table class="zc-table"><thead><tr><th>Réalisation</th><th>Période</th><th>Type de gain</th><th>Hypothèses</th><th>Coûts inclus</th></tr></thead><tbody>{rows}</tbody></table></div>'
    else:
        roi_inner = empty("Aucune mesure ROI client publiée à ce jour",
                          "Les mesures seront publiées réalisation par réalisation, avec l'accord du client, la période étudiée, les hypothèses et les coûts inclus. "
                          "En attendant, le simulateur ci-dessous permet d'estimer un ordre de grandeur pour votre propre projet.")
    body += section("Résultats mesurés", "ROI des réalisations ZirconAI", roi_inner, alt=True, sid="resultats")
    d = SIM_DEFAULTS
    fields = [("people", "Nombre de collaborateurs concernés", d["people"], "1", "0", ""), ("rate", "Coût horaire moyen chargé", d["rate"], "1", "0", "€ / h"),
              ("hours", "Heures consacrées aux tâches répétitives", d["hours"], "0.5", "0", "h / semaine / collaborateur"), ("auto", "Pourcentage d'automatisation envisagé", d["auto"], "1", "0", "%"),
              ("project", "Coût estimé du projet", d["project"], "500", "0", "€ (investissement initial)"), ("run", "Coût mensuel de fonctionnement", d["run"], "50", "0", "€ / mois (API, tokens, hébergement, maintenance)")]
    inputs = "".join(f'<label>{e(l)}<span class="zc-in"><input type="number" inputmode="decimal" name="{k}" value="{v}" step="{st}" min="{mn}"{" max=\"100\"" if k == "auto" else ""} required>'
                     f'<em>{e(u)}</em></span></label>' for k, l, v, st, mn, u in fields)
    sim = f'''<div class="zc-sim" id="zc-sim">
<form class="zc-sim-form" novalidate aria-describedby="zc-sim-disclaimer">{inputs}<button type="reset" class="btn">Réinitialiser</button></form>
<div class="zc-sim-out" aria-live="polite">
<div class="zc-kpis">
<div class="zc-kpi"><span>Économies mensuelles estimées</span><b data-out="monthly">—</b><i data-out="monthlyNet"></i></div>
<div class="zc-kpi"><span>Économies annuelles estimées</span><b data-out="annual">—</b><i data-out="annualNet"></i></div>
<div class="zc-kpi"><span>ROI prévisionnel (1re année)</span><b data-out="roi">—</b><i>gain annuel net ÷ investissement</i></div>
<div class="zc-kpi"><span>Délai de retour sur investissement</span><b data-out="payback">—</b><i data-out="hoursSaved"></i></div>
</div>
<figure class="zc-sim-chart"><svg data-out="chart" viewBox="0 0 640 240" role="img" aria-label="Trésorerie cumulée du projet sur 36 mois"></svg>
<figcaption>Trésorerie cumulée estimée sur 36 mois : investissement initial, puis gain mensuel net.</figcaption></figure>
</div></div>
<p class="zc-note zc-warn" id="zc-sim-disclaimer"><b>Simulation, pas une garantie.</b> Les résultats dépendent entièrement des valeurs saisies. Hypothèses : 52 semaines ÷ 12 = 4,33 semaines par mois ;
le temps libéré est valorisé au coût horaire saisi (il peut être réaffecté plutôt qu'économisé) ; la montée en charge, les revenus supplémentaires et la fiscalité ne sont pas modélisés.
Les valeurs proposées par défaut sont un exemple de saisie, pas des résultats observés chez un client.</p>
<noscript><p class="zc-note">Le simulateur nécessite JavaScript. Les formules de calcul sont détaillées plus haut.</p></noscript>'''
    body += section("Simulateur ROI", "Estimez le potentiel économique de votre projet IA", sim, sid="simulateur",
                    intro="Renseignez vos propres valeurs : le calcul applique les formules ci-dessus, directement dans votre navigateur. Aucune donnée n'est envoyée.")
    rep3d = f"""<div class="zc-r3d" id="zc-r3d">
<div class="zc-r3d-bar"><span class="zc-badge st-demo">Données d'exemple</span>
<div class="zc-r3d-legend"><i style="--c:#8fb7ff"></i>Utilisateurs actifs<i style="--c:#E7C468"></i>Requêtes IA<i style="--c:#66e291"></i>Heures gagnées + courbe de productivité</div>
<div class="zc-r3d-ctl"><button type="button" class="btn" data-act="play">▶ Lecture</button><button type="button" class="btn" data-act="rotate" aria-pressed="true">Rotation auto</button></div></div>
<div class="zc-r3d-stage"><canvas tabindex="0" role="img" aria-label="Graphique 3D : évolution mensuelle des utilisateurs actifs de l'IA, des requêtes IA et des heures gagnées. Faites glisser ou utilisez les flèches pour pivoter."></canvas><div class="zc-r3d-tip" hidden></div></div>
<label class="zc-r3d-time">Chronologie <input type="range" min="1" max="12" value="12" aria-label="Nombre de mois affichés"></label>
<div class="zc-kpis zc-r3d-kpis"><div class="zc-kpi" data-k="month"><span>Période</span><b>—</b><i></i></div><div class="zc-kpi" data-k="users"><span>Utilisateurs actifs</span><b>—</b><i></i></div>
<div class="zc-kpi" data-k="req"><span>Requêtes IA / mois</span><b>—</b><i></i></div><div class="zc-kpi" data-k="hours"><span>Heures gagnées</span><b>—</b><i></i></div>
<div class="zc-kpi" data-k="prod"><span>Gain de productivité</span><b>—</b><i></i></div></div>
<details class="zc-card zc-r3d-data"><summary>Utiliser vos propres données</summary>
<p>Collez un mois par ligne : <code>mois ; utilisateurs actifs ; requêtes IA ; heures gagnées</code> (2 à 36 mois). Le calcul se fait dans votre navigateur : rien n'est envoyé.</p>
<textarea rows="8" spellcheck="false" aria-label="Données du rapport">Mois;Utilisateurs actifs;Requêtes IA;Heures gagnées\nJanv.;12;840;36\nFévr.;18;1460;61\nMars;25;2310;98\nAvr.;31;3150;142\nMai;38;4020;191\nJuin;44;4900;236\nJuil.;47;5260;262\nAoût;45;4980;249\nSept.;56;6430;331\nOct.;64;7550;402\nNov.;71;8620;468\nDéc.;78;9710;531</textarea>
<label class="zc-r3d-hm">Heures travaillées par utilisateur et par mois <input type="number" name="hm" value="151.67" min="1" step="0.01"></label>
<div class="zc-ctas"><button type="button" class="btn filled" data-act="apply">Mettre à jour le rapport</button><button type="button" class="btn" data-act="sample">Revenir à l'exemple</button></div>
<p class="zc-r3d-msg" role="status" aria-live="polite"></p></details>
</div>
<p class="zc-note zc-warn"><b>Modèle de démonstration.</b> Les valeurs affichées par défaut sont fictives et servent uniquement à illustrer le rapport : ce ne sont pas des résultats clients.
Gain de productivité = heures gagnées du mois ÷ (utilisateurs actifs × heures travaillées par mois).</p>
<script defer src="assets/zc-report3d.js?v=4"></script>"""
    body += section("Reporting IA", "Modèle de reporting 3D : usage de l'IA et productivité", rep3d, sid="reporting", alt=True,
                    intro="Un rapport interactif pour suivre, mois après mois, l'adoption de l'IA par vos équipes et les heures gagnées. Faites pivoter la vue, lancez la lecture chronologique ou chargez vos propres chiffres.")
    qa = [("Comment calculer le ROI d'un projet d'intelligence artificielle ?",
           "ROI (%) = (gain annuel net ÷ investissement initial) × 100, où le gain annuel net est égal aux économies annuelles plus les revenus supplémentaires attribuables à la solution, moins les coûts annuels supplémentaires (API, tokens, infrastructure, maintenance)."),
          ("Quelle différence entre un gain constaté et un gain estimé ?",
           "Un gain constaté est mesuré après la mise en production, par comparaison avec une situation de départ chiffrée. Un gain estimé est calculé à partir de mesures partielles ; un gain potentiel est un ordre de grandeur avant projet ; un objectif est une cible."),
          ("Les résultats du simulateur sont-ils garantis ?",
           "Non. Le simulateur applique des formules aux valeurs que vous saisissez. C'est une estimation indicative, qui ne remplace pas une étude chiffrée de votre situation."),
          ("Quels coûts faut-il inclure dans le calcul ?",
           "Le coût d'implémentation (investissement initial), puis les coûts récurrents : API et tokens, infrastructure IA, hébergement, maintenance et supervision.")]
    body += faq(qa, "fr") + cta_band("fr", "Passez de la simulation à une mesure réelle",
                                     "Nous chiffrons votre situation de départ, cadrons le projet et suivons les gains constatés après la mise en production.")
    svc = {"@context": "https://schema.org", "@type": "Service", "name": "Mesure du ROI des projets d'intelligence artificielle", "provider": org_ref,
           "serviceType": ["Étude de ROI IA", "Suivi des coûts IA", "Mesure de la productivité"], "url": BASE + "ai-business-roi", "areaServed": ["France", "Europe", "Tunisie"]}
    app = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Simulateur ROI IA ZirconAI", "applicationCategory": "BusinessApplication", "operatingSystem": "Web",
           "url": BASE + "ai-business-roi#simulateur", "inLanguage": "fr-FR", "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
           "publisher": org_ref, "description": "Estimation indicative des économies, du ROI et du délai de retour d'un projet IA à partir de vos propres valeurs."}
    built.append(page("ai-business-roi.html", "fr", "ROI de l'IA : méthode et simulateur gratuit | ZirconAI",
                      "Mesurez la rentabilité de vos projets IA : formules du ROI, gains constatés ou estimés, coûts des tokens et simulateur ROI gratuit.",
                      body, [HOME, HUB, ("ROI de l'IA", "ai-business-roi")], [svc, app, faq_ld(qa)], active="realisations"))
    finalize("ai-business-roi.html")

    # ============================================================ /case-studies
    body = ASSETS + hero("Études de cas", "Études de cas et histoires de transformation IA",
                         "Des histoires structurées autour d'une vraie problématique résolue : contexte, analyse, solution, architecture, AI Skills, étapes, résultats et retour d'expérience. "
                         "Aucun récit fictif n'est présenté comme une réalisation réelle.",
                         [("Voir les réalisations", "success-stories"), ("Success stories mondiales", "etudes-de-cas.html")], crumbs=[HOME, HUB, ("Études de cas", None)])
    inner = ("".join(case_article(c) for c in S["cases"]) if S["cases"] else
             empty("Études de cas clients en préparation",
                   "Les premières études de cas sont en cours de rédaction et de validation avec les entreprises concernées. Les cas confidentiels seront anonymisés, "
                   "avec l'autorisation écrite du client.", [("Analyses d'adoptions publiques", "etudes-de-cas.html")]))
    body += section("Études de cas clients", "Réalisations documentées", inner, sid="cas")
    body += section("Structure", "Douze étapes pour chaque étude de cas", '<ol class="zc-steps zc-steps-grid">' + "".join(f"<li>{e(lab)}</li>" for _, lab in CASE_SECTIONS) + "</ol>",
                    alt=True, intro="Une structure commune, rédigée dans un style professionnel, précis et accessible, pour comparer les réalisations entre elles.")
    own = []
    for key in ("tower", "growth"):
        p = PRODUCTS[key]
        need, cap_ids = PRODUCT_LINKS[key]
        feats = [f[0] for grp in p["groups"] for f in grp[1]][:8]
        own.append(f'''<article class="zc-card zc-case">{badge("st-available", PSTATUS[p["status"]][0])}<span class="zc-kicker">Produit ZirconAI — conception interne</span><h3>{e(p["name"])}</h3>
<h4>Besoin métier</h4><p>{e(need)}.</p><h4>Solution</h4><p>{e(p["desc"][0])}</p><h4>Fonctionnalités disponibles</h4>{ul(feats)}
<h4>AI Skills associées</h4><p>{e(", ".join(caps[c][2] for c in cap_ids))}</p>
<p class="zc-note">Réalisation interne : ce produit est conçu et exploité par ZirconAI. Ce n'est pas une étude de cas client, et aucun résultat client n'y est rattaché.</p>
<a class="zc-more" href="{p["fr_slug"]}">Découvrir {e(p["name"])} →</a></article>''')
    for ip in INTERNAL_PROJECTS:
        own.append(f'''<article class="zc-card zc-case" id="{e(ip["id"])}">{badge(ip["status_cls"], ip["status"] + " · v" + ip["version"])}<span class="zc-kicker">Réalisation interne — moteur IA</span><h3>{e(ip["name"])}</h3>
<h4>Besoin métier</h4><p>{e(ip["need"])}</p><h4>Solution</h4><p>{e(ip["solution"])}</p><h4>Livré dans la version {e(ip["version"])}</h4>{ul(ip["delivered"])}
<h4>Prochaines étapes</h4>{ul(ip["roadmap"])}<h4>Technologies</h4><p>{e(", ".join(ip["tech"]))}</p>
<h4>AI Skills associées</h4><p>{e(", ".join(caps[c][2] for c in ip["skills"]))}</p>
<p class="zc-note">Prototype : ce n'est pas encore un service en production, et aucun résultat client n'y est rattaché. Le connecteur MCP fait partie de la feuille de route.</p>
<a class="zc-more" href="{e(ip["repo"])}" rel="noopener" target="_blank">Voir le code sur GitHub →</a></article>''')
    body += section("Réalisations internes", "Les produits et moteurs IA conçus par ZirconAI", '<div class="zc-grid cols-3">' + "".join(own) + "</div>",
                    intro="En complément des études de cas clients, voici les réalisations dont ZirconAI est elle-même maître d'ouvrage, présentées comme telles et avec leur statut réel.")
    body += cta_band("fr")
    cp = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Études de cas ZirconAI", "url": BASE + "case-studies", "inLanguage": "fr-FR", "about": org_ref,
          "isPartOf": {"@type": "WebPage", "url": BASE + "success-stories"}, "dateModified": LAST_REVIEW,
          "mentions": [{"@type": "SoftwareApplication", "name": PRODUCTS[k]["name"], "url": BASE + PRODUCTS[k]["fr_slug"], "applicationCategory": "BusinessApplication", "operatingSystem": "Web"} for k in ("tower", "growth")]
                      + [{"@type": "SoftwareSourceCode", "name": ip["name"], "codeRepository": ip["repo"], "programmingLanguage": "Python", "version": ip["version"],
                          "creativeWorkStatus": ip["status"], "author": org_ref, "url": BASE + "case-studies#" + ip["id"]} for ip in INTERNAL_PROJECTS]}
    arts = [{"@context": "https://schema.org", "@type": "Article", "headline": c["title"], "author": org_ref, "publisher": org_ref, "inLanguage": "fr-FR",
             "url": BASE + "case-studies#" + c["id"], "datePublished": c["published_at"]} for c in S["cases"]]
    built.append(page("case-studies.html", "fr", "Études de cas : transformations IA réelles | ZirconAI",
                      "Études de cas ZirconAI en 12 étapes : problème, analyse, solution IA, architecture, AI Skills, résultats opérationnels et économiques.",
                      body, [HOME, HUB, ("Études de cas", "case-studies")], [cp] + arts, active="realisations", og_type="article" if arts else "website"))
    finalize("case-studies.html")
    return built


def skills_matrix_section(g):
    """Section « Matrice des compétences » ajoutée à ai-skills.html."""
    e, section = g["e"], g["section"]
    def benef(cid):
        d = CAP_DELIVERIES.get(cid)
        if not d:
            return "Aucune publication autorisée à ce jour"
        groups = {}
        for x in d:
            groups.setdefault((x["client"], x["period"].lower()), []).append(x)
        return "; ".join(f"{c} — {len(v)} réalisation{'s' if len(v) > 1 else ''} ({p})" for (c, p), v in groups.items())

    def resmes(cid):
        d = [x for x in CAP_DELIVERIES.get(cid, []) if x["success_rate"] is not None]
        return "; ".join(f"{x['title']} : {x['success_rate']} ({x['success_basis']})" for x in d) if d else "Non publiés — aucune mesure client validée"

    rows = []
    for cid, cat, name, desc, prob, how, tech, uses, status, proofs in AI_CAPABILITIES:
        lab, cls = CAP_STATUS[status]
        pr = " · ".join(f'<a href="{u}">{e(t)}</a>' for t, u in proofs)
        rows.append(f'''<details class="zc-card zc-cap" data-cat="{cat}" data-status="{status}" id="cap-{cid}"><summary><span class="zc-badge {cls}">{e(lab)}</span><b>{e(name)}</b><span class="zc-cap-d">{e(desc)}</span></summary>
<dl><dt>Problématique résolue</dt><dd>{e(prob)}</dd><dt>Fonctionnement</dt><dd>{e(how)}</dd><dt>Technologies associées</dt><dd>{e(", ".join(tech))}</dd>
<dt>Cas d'utilisation</dt><dd>{e(", ".join(uses))}</dd><dt>Niveau de maturité</dt><dd>{e(CAP_MATURITY[status])}</dd>
<dt>Entreprise bénéficiaire</dt><dd>{e(benef(cid))}</dd><dt>Résultats mesurables</dt><dd>{e(resmes(cid))}</dd>
<dt>Preuves</dt><dd>{pr}</dd></dl></details>''')
    cnt = {k: sum(1 for c in AI_CAPABILITIES if c[8] == k) for k in CAP_STATUS}
    f1 = '<div class="zc-mfilter" role="group" aria-label="Filtrer par catégorie" data-key="cat"><button type="button" data-v="all" aria-pressed="true">Toutes les catégories</button>' + "".join(
        f'<button type="button" data-v="{k}" aria-pressed="false">{e(v)}</button>' for k, v in CAP_CATS) + "</div>"
    f2 = '<div class="zc-mfilter" role="group" aria-label="Filtrer par statut" data-key="status"><button type="button" data-v="all" aria-pressed="true">Tous les statuts</button>' + "".join(
        f'<button type="button" data-v="{k}" aria-pressed="false">{e(CAP_STATUS[k][0])} ({cnt[k]})</button>' for k in CAP_STATUS if cnt[k]) + "</div>"
    groups = "".join(f'<div class="zc-capgroup" data-group="{k}"><h3 class="zc-capgroup-h">{e(v)}</h3>' + "".join(r for r, c in zip(rows, AI_CAPABILITIES) if c[1] == k) + "</div>" for k, v in CAP_CATS)
    legend = " ; ".join(f"<b>{e(CAP_STATUS[k][0])}</b> — {e(CAP_MATURITY[k].lower())}" for k in CAP_STATUS)
    inner = (f'<div class="zc-matrix" id="zc-matrix">{f1}{f2}<p class="zc-mcount" aria-live="polite"></p>{groups}</div>'
             f'<p class="zc-note">Statuts : {legend}. Une compétence n\'est présentée comme livrée chez un client que si la livraison est documentée et sa publication autorisée — '
             f'{cnt["livre"]} compétence(s) concernée(s) à ce jour. Voir aussi <a href="/success-stories">nos réalisations</a> et le <a href="/ai-business-roi">ROI de l\'IA</a>.</p>')
    return ('<link rel="stylesheet" href="assets/zc-success.css?v=4"/><script defer src="assets/zc-success.js?v=3"></script>' +
            section("Compétences livrées", "Nos AI Skills — des compétences IA transformées en solutions opérationnelles", inner, sid="matrice",
                    intro=f"{len(AI_CAPABILITIES)} compétences réparties en cinq domaines, chacune avec son statut réel, son niveau de maturité et ses preuves sur ce site."))
