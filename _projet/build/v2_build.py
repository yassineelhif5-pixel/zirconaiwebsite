"""Build the v2 ZirconAI site (AI-native SaaS positioning)."""
import re, json, sys, pathlib, html as H
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from v2_data import *
from v2_agents import AGENTS, STATUS_LABEL, portrait
from v2_success import build_success_pages, skills_matrix_section
from v2_founder import build_founder_page
from success_data import CAP_DELIVERIES

ROOT = pathlib.Path(sys.argv[1])
BASE = "https://zirconai.fr/"
e = lambda s: H.escape(str(s), quote=True)
TPL = (pathlib.Path(__file__).parent / "template_saas.html").read_text(encoding="utf-8")

# ------------------------------------------------------------------ template pieces
head = TPL[:TPL.index("</head>")]
head = re.sub(r'<script type="application/ld\+json">.*?</script>', "", head, flags=re.S)
head = re.sub(r'<style id="(zc-footer-links-css|zc-saas-extra)">.*?</style>', "", head, flags=re.S)
head = re.sub(r'<link rel="alternate" type="application/rss\+xml"[^>]*/>', "", head)
CSP_OLD = re.search(r'<meta content="(default-src[^"]*)" http-equiv="Content-Security-Policy"/>', head).group(1)
CSP_NEW = ("default-src 'self'; base-uri 'self'; object-src 'none'; form-action 'self' mailto:; img-src 'self' data:; "
           "font-src 'self' https://fonts.gstatic.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
           "script-src 'self' 'unsafe-inline' https://challenges.cloudflare.com; connect-src 'self'; "
           "frame-src https://challenges.cloudflare.com; media-src 'self'; upgrade-insecure-requests")
head = head.replace(CSP_OLD, CSP_NEW)
head = head.replace("microphone=()", "microphone=(self)")
footer_tpl = TPL[TPL.index("<footer>"):]
footer_tpl = re.sub(r'<script id="zirconai-modern-ui">.*?</script>', "", footer_tpl, flags=re.S)
footer_tpl = re.sub(r'<div aria-label="Plan du site" class="zc-footer-links" role="navigation">.*?</div>\n</div>\n', "@@LINKS@@\n", footer_tpl, count=1, flags=re.S)
assert "@@LINKS@@" in footer_tpl, "footer links marker"
footer_tpl = re.sub(r'<script defer src="assets/zc-assistant\.js[^"]*"></script>',
                    '<script defer src="assets/zc-site.js?v=4"></script>\n<script defer src="assets/zc-assistant.js?v=4"></script>', footer_tpl, count=1)
assert "zc-site.js" in footer_tpl, "zc-site.js missing from footer"
footer_tpl = footer_tpl.replace("Cyber Security</span>", "AI Agents</span>", 1).replace(
    '<span class="footer-badge">AI Agents</span>\n<span class="footer-badge">SaaS Solutions</span>\n<span class="footer-badge">Big Data</span>',
    '<span class="footer-badge">Intelligent SaaS</span>\n<span class="footer-badge">AI Skills</span>\n<span class="footer-badge">AI Cost Intelligence</span>')

ORG = {"@context": "https://schema.org", "@type": "Organization", "@id": BASE + "#organization", "name": "ZirconAI Technology", "legalName": "ZirconAI Technology", "alternateName": ["ZirconAI", "ZirconAI Technologie"], "url": BASE,
       "logo": BASE + "assets/zirconai-logo-2026.webp", "email": MAIL, "slogan": "Intelligence Engineered. Automation Reimagined.",
       "description": "ZirconAI Technology (ZirconAI) est une entreprise technologique spécialisée en intelligence artificielle, basée à Paris. Elle couvre tout ce qui entoure l'IA : stratégie et architecture IA, agents IA, AI Skills, IA locale et cloud, automatisation, connecteurs MCP sur mesure, intégration et migration, sécurité et maîtrise des coûts de l'IA, mesure du ROI, formation, ainsi que ses propres produits SaaS intelligents (Smart Tower Project, GrowthAI, ZirconAI Migration, Intelligence SaaS Control Tower, DOCYRA AI, ZirconAI Academy).",
       "address": {"@type": "PostalAddress", "addressLocality": "Paris", "addressCountry": "FR"},
       "areaServed": ["France", "Europe", "Tunisie", "Maghreb"],
       "knowsAbout": ["Intelligent SaaS", "AI agents", "Multi-agent orchestration", "AI Skills engineering", "AI cost optimization", "Token optimization", "Enterprise AI architecture", "Hybrid AI", "Local AI", "Intelligent IT migration", "Human-AI collaboration", "Model Context Protocol (MCP) connectors", "AI ROI measurement", "Generative Engine Optimization (GEO)"],
       "contactPoint": {"@type": "ContactPoint", "email": MAIL, "contactType": "sales", "availableLanguage": ["French", "English"], "url": BASE + "contact.html"},
       "sameAs": [BLOG_URL, TOWER, GROWTH] + [u for _, u, _ in SOCIAL]}


def ld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + "</script>"


def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(items)]}


def faq_ld(qa):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}


# ------------------------------------------------------------------ navigation
NAV = {
 "fr": [
  ("Produits", "produits", [("Smart Tower", "smart-tower.html", "Gestion de projet IA — essai gratuit"), ("GrowthAI", "growthai.html", "SEO, GEO & prospection — disponible"), ("ZirconAI Migration", "zirconai-migration.html", "Migration de données et documents — 3 janv. 2027"), ("SaaS Control Tower", "saas-control-tower.html", "Pilotage des IA de développement — bêta"), ("DOCYRA AI", "docyra-ai.html", "Gestion documentaire IA — bientôt"), ("ZirconAI Academy", "zirconai-academy.html", "Formation IA — bientôt"), ("Tous les produits", "produits.html", None)]),
  ("Équipe IA", "team", [("Nos agents", "ai-team.html", "14 intelligences spécialisées"), ("Intelligence connectée", "ai-team.html#connected", None), ("Parler à Victor", "ai-team.html#victor", "Orchestrateur IA en chef")]),
  ("Transformation IA", "transfo", [("Stratégie IA", "transformation-ia.html#strategie", None), ("Architecture IA", "transformation-ia.html#architecture", None), ("Migration intelligente", "migration-intelligente.html", "De l'IT traditionnelle à l'organisation intelligente"), ("Connecteurs MCP sur mesure", "transformation-ia.html#mcp", "Reliez vos assistants IA à vos applications"), ("IA locale & privée", "transformation-ia.html#ia-locale", None), ("Cloud & IA hybride", "transformation-ia.html#cloud", None)]),
  ("AI Skills", "skills", [("Skills Engineering", "ai-skills.html", None), ("AI Cost Intelligence", "ai-cost-intelligence.html", "Budgets, tokens, modèles"), ("Token Optimization", "ai-cost-intelligence.html#token", None), ("Galerie de Skills", "ai-skills.html#galerie", None)]),
  ("Technologie", "tech", [("Écosystème IA", "technologies.html", None), ("Fournisseurs technologiques", "technologies.html#fournisseurs", None), ("Démonstrations d'architecture", "technologies.html#demos", None)]),
  ("Réalisations", "realisations", [("Nos réalisations", "/success-stories", "Vue d'ensemble et indicateurs"), ("Entreprises accompagnées", "/success-stories/14-companies", "Fiches de réalisation"), ("Études de cas", "/case-studies", None), ("Témoignages", "/temoignages", None), ("ROI & simulateur", "/ai-business-roi", "Estimez la rentabilité de votre projet"), ("Reporting IA 3D", "/ai-business-roi#reporting", "Usage de l'IA et productivité"), ("AI Skills livrées", "ai-skills.html#matrice", None), ("Success stories mondiales", "etudes-de-cas.html", "Analyses indépendantes")]),
 ],
 "en": [
  ("Products", "produits", [("Smart Tower", "en-smart-tower.html", "AI project management — free trial"), ("GrowthAI", "en-growthai.html", "SEO, GEO & prospecting — available"), ("ZirconAI Migration", "en-zirconai-migration.html", "Data & document migration — 3 Jan 2027"), ("SaaS Control Tower", "en-saas-control-tower.html", "Development AI control — beta"), ("DOCYRA AI", "en-docyra-ai.html", "AI document management — coming soon"), ("ZirconAI Academy", "en-zirconai-academy.html", "AI learning — coming soon")]),
  ("AI Team", "team", [("Meet our agents", "en-ai-team.html", "14 specialised intelligences"), ("Connected intelligence", "en-ai-team.html#connected", None), ("Talk to Victor", "en-ai-team.html#victor", "Chief AI Orchestrator")]),
  ("AI Transformation", "transfo", [("AI transformation (FR)", "transformation-ia.html", None), ("Intelligent migration (FR)", "migration-intelligente.html", None)]),
  ("AI Skills", "skills", [("AI Cost Intelligence", "en-ai-cost-intelligence.html", "Budgets, tokens, models"), ("Token Optimization", "en-ai-cost-intelligence.html#token", None), ("Skills gallery (FR)", "ai-skills.html#galerie", None)]),
  ("Technology", "tech", [("AI ecosystem (FR)", "technologies.html", None), ("Global success stories (FR)", "etudes-de-cas.html", None), ("Our track record (FR)", "/success-stories", None), ("AI ROI simulator (FR)", "/ai-business-roi", None)]),
 ]}


def header(lang, active, alt):
    items = []
    for label, key, sub in NAV[lang]:
        links = "".join(f'<a href="{u}">{e(t)}{("<small>" + e(s) + "</small>") if s else ""}</a>' for t, u, s in sub)
        items.append(f'<div class="zc-dd{" active" if key == active else ""}"><button type="button" aria-expanded="false" aria-haspopup="true">{e(label)}</button><div class="zc-menu">{links}</div></div>')
    if lang == "fr":
        tail = (f'<div class="zc-dd{" active" if active == "about" else ""}"><button type="button" aria-expanded="false" aria-haspopup="true">À propos</button><div class="zc-menu"><a href="apropos.html">ZirconAI<small>Notre entreprise</small></a><a href="notre-fondateur.html">Notre fondateur<small>Parcours et certifications</small></a></div></div>'
                f'<a href="contact.html"{" class=\"active\"" if active == "contact" else ""}>Contact</a>'
                f'<a class="zc-lang" href="{alt or "en.html"}" hreflang="en" lang="en">EN</a>'
                '<a class="zc-cta" href="ai-team.html#victor" data-talk-victor>Parler à Victor</a>')
    else:
        tail = (f'<a href="en-contact.html"{" class=\"active\"" if active == "contact" else ""}>Contact</a>'
                f'<a class="zc-lang" href="{alt or "index.html"}" hreflang="fr" lang="fr">FR</a>'
                '<a class="zc-cta" href="en-ai-team.html#victor" data-talk-victor>Talk to Victor</a>')
    home = "index.html" if lang == "fr" else "en.html"
    return (f'<body>\n<a class="skip" href="#main" style="position:absolute;left:-9999px">{"Aller au contenu" if lang == "fr" else "Skip to content"}</a>\n'
            '<div id="scroll-progress"></div>\n<div class="grain"></div>\n<header>\n<nav aria-label="Navigation principale">\n'
            f'<a aria-label="ZirconAI — {"Accueil" if lang == "fr" else "Home"}" class="logo" href="{home}"><img alt="Logo ZirconAI" decoding="async" src="assets/zirconai-logo-2026.webp" width="700" height="700"/></a>\n'
            f'<button class="zc-burger" type="button" aria-label="Menu" aria-expanded="false">☰</button>\n<div class="zc-nav">{"".join(items)}{tail}</div>\n</nav>\n</header>\n')


FOOT_LINKS = {
 "fr": [("Produits", [("Smart Tower", "smart-tower.html"), ("GrowthAI", "growthai.html"), ("ZirconAI Migration", "zirconai-migration.html"), ("SaaS Control Tower", "saas-control-tower.html"), ("DOCYRA AI", "docyra-ai.html"), ("ZirconAI Academy", "zirconai-academy.html"), ("Tous les produits", "produits.html")]),
        ("Équipe IA", [("Nos agents", "ai-team.html"), ("Intelligence connectée", "ai-team.html#connected"), ("Parler à Victor", "ai-team.html#victor"), ("Ziricon — architecte IA", "ziricon-assistant.html")]),
        ("Transformation", [("Transformation IA", "transformation-ia.html"), ("Migration intelligente", "migration-intelligente.html"), ("Cybersécurité IA", "security.html"), ("Méthode", "methode.html")]),
        ("AI Skills & Tech", [("AI Skills", "ai-skills.html"), ("AI Cost Intelligence", "ai-cost-intelligence.html"), ("Écosystème IA", "technologies.html"), ("Success stories", "etudes-de-cas.html")]),
        ("Réalisations", [("Nos réalisations", "/success-stories"), ("Entreprises accompagnées", "/success-stories/14-companies"), ("Études de cas", "/case-studies"), ("Témoignages", "/temoignages"), ("ROI & simulateur", "/ai-business-roi")]),
        ("ZirconAI", [("À propos", "apropos.html"), ("Notre fondateur", "notre-fondateur.html"), ("Blog", "blog.html"), ("Contact", "contact.html"), ("English", "en.html"), (MAIL, "mailto:" + MAIL)])],
 "en": [("Products", [("Smart Tower", "en-smart-tower.html"), ("GrowthAI", "en-growthai.html"), ("ZirconAI Migration", "en-zirconai-migration.html"), ("SaaS Control Tower", "en-saas-control-tower.html"), ("DOCYRA AI", "en-docyra-ai.html"), ("ZirconAI Academy", "en-zirconai-academy.html")]),
        ("AI Team", [("Meet our agents", "en-ai-team.html"), ("Talk to Victor", "en-ai-team.html#victor")]),
        ("AI Skills", [("AI Cost Intelligence", "en-ai-cost-intelligence.html"), ("Token Optimization", "en-ai-cost-intelligence.html#token")]),
        ("French site", [("Accueil (FR)", "index.html"), ("Transformation IA", "transformation-ia.html"), ("Success stories", "etudes-de-cas.html")]),
        ("ZirconAI", [("Contact", "en-contact.html"), (MAIL, "mailto:" + MAIL)])],
}


def social_html(lang):
    label = "Suivez ZirconAI" if lang == "fr" else "Follow ZirconAI"
    links = "".join(f'<a class="zc-social" href="{u}" rel="noopener me" target="_blank" aria-label="ZirconAI sur {n}" title="{n}"><span aria-hidden="true">{e(g)}</span>{n}</a>' for n, u, g in SOCIAL)
    return f'\n<span class="footer-kicker">{label}</span>\n<div class="footer-social" aria-label="{label}">{links}</div>'


def footer(lang):
    cols = "".join(f'<div><span class="zc-fl-title">{e(t)}</span>' + "".join(f'<a href="{u}">{e(n)}</a>' for n, u in links) + "</div>" for t, links in FOOT_LINKS[lang])
    f = re.sub(r'(<div aria-label="Expertises" class="footer-badges">.*?</div>)', lambda m: m.group(1) + social_html(lang), footer_tpl, count=1, flags=re.S)
    f = f.replace('<div class="footer-meta">© 2026 ZIRCONAI TECHNOLOGY — PARIS, FRANCE</div>',
                  '<div class="footer-meta">© 2026 ZIRCONAI TECHNOLOGY — PARIS, FRANCE</div><p class="zc-legal-note">' +
                  ("ZirconAI Technology exerce dans le respect du droit européen, notamment du RGPD." if lang == "fr" else "ZirconAI Technology operates in compliance with European Union law, including the GDPR.") + '</p>', 1)
    f = f.replace("@@LINKS@@", f'<div aria-label="{"Plan du site" if lang == "fr" else "Site map"}" class="zc-footer-links" role="navigation">{cols}</div>')
    if lang == "en":
        f = f.replace("Construisons les entreprises intelligentes de demain.", "One Connected Intelligence. Infinite Possibilities.")
        f = f.replace("Des solutions d’intelligence artificielle, de cybersécurité et d’automatisation conçues pour transformer durablement vos opérations.",
                      "Intelligent SaaS products, proprietary AI agents and specialised AI Skills — Intelligence Engineered. Automation Reimagined.")
        f = f.replace("Expertises ZirconAI", "ZirconAI expertise").replace("Systèmes opérationnels", "Systems operational")
    else:
        f = f.replace("Construisons les entreprises intelligentes de demain.", "Une intelligence connectée. Des possibilités infinies.")
        f = f.replace("Des solutions d’intelligence artificielle, de cybersécurité et d’automatisation conçues pour transformer durablement vos opérations.",
                      "Des produits SaaS intelligents, des agents IA propriétaires et des AI Skills spécialisées — l'intelligence conçue, l'automatisation réinventée.")
    return f


def page(slug, lang, title, desc, body, crumbs, lds=(), alt=None, active=None, og_type="website"):
    url = BASE + ("" if slug == "index.html" else slug)
    h = head
    h = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", h, flags=re.S)
    for pat, val in [(r'<meta content="[^"]*" name="description"/>', f'<meta content="{e(desc)}" name="description"/>'),
                     (r'<link href="[^"]*" rel="canonical"/>', f'<link href="{url}" rel="canonical"/>'),
                     (r'<meta content="[^"]*" property="og:title"/>', f'<meta content="{e(title)}" property="og:title"/>'),
                     (r'<meta content="[^"]*" property="og:description"/>', f'<meta content="{e(desc)}" property="og:description"/>'),
                     (r'<meta content="[^"]*" property="og:url"/>', f'<meta content="{url}" property="og:url"/>'),
                     (r'<meta content="[^"]*" property="og:type"/>', f'<meta content="{og_type}" property="og:type"/>'),
                     (r'<meta content="[^"]*" name="twitter:title"/>', f'<meta content="{e(title)}" name="twitter:title"/>'),
                     (r'<meta content="[^"]*" name="twitter:description"/>', f'<meta content="{e(desc)}" name="twitter:description"/>')]:
        h, n = re.subn(pat, lambda m, v=val: v, h, count=1)
        assert n == 1, pat
    if lang == "en":
        h = h.replace('<html lang="fr">', '<html lang="en">').replace('content="fr_FR" property="og:locale"', 'content="en_US" property="og:locale"')
    extra = '<link rel="stylesheet" href="assets/zc-site.css?v=8"/>\n'
    extra += f'<link rel="alternate" type="application/rss+xml" title="Blog ZirconAI" href="{BLOG_URL}feeds/posts/default?alt=rss"/>\n'
    if alt:
        fr, en = (slug, alt) if lang == "fr" else (alt, slug)
        frU = BASE + ("" if fr == "index.html" else fr)
        extra += f'<link rel="alternate" hreflang="fr" href="{frU}"/><link rel="alternate" hreflang="en" href="{BASE + en}"/><link rel="alternate" hreflang="x-default" href="{frU}"/>\n'
    extra += ld(ORG) + "".join(ld(o) for o in lds)
    if crumbs:
        extra += ld(crumbs_ld(crumbs))
    out = h + extra + "\n</head>\n" + header(lang, active, alt) + f'<main id="main" class="zc-main">\n{body}\n</main>\n' + footer(lang)
    # L'accueil a une seule adresse : « / » (évite le doublon /index.html dans Google)
    out = out.replace('href="index.html"', 'href="/"').replace('href="/index.html"', 'href="/"').replace(BASE + "index.html", BASE)
    (ROOT / slug).write_text(out, encoding="utf-8")
    return slug


# ------------------------------------------------------------------ html helpers
def crumbs_html(items, lang):
    parts = []
    for i, (n, u) in enumerate(items):
        parts.append(e(n) if i == len(items) - 1 else f'<a href="{u or "index.html"}">{e(n)}</a>')
    return f'<div class="zc-crumbs" role="navigation" aria-label="{"Fil d’Ariane" if lang == "fr" else "Breadcrumb"}">{" / ".join(parts)}</div>'


def btns(items):
    out = []
    for i, it in enumerate(items):
        t, u = it[0], it[1]
        attrs = ' rel="noopener" target="_blank"' if u.startswith("http") else ""
        if len(it) > 2 and it[2] == "victor":
            attrs += " data-talk-victor"
        out.append(f'<a class="btn{" filled" if i == 0 else ""}" href="{u}"{attrs}>{e(t)}</a>')
    return '<div class="zc-ctas">' + "".join(out) + "</div>"


def hero(eyebrow, h1, lead, ctas, crumbs=None, slogan=None, lang="fr", badge=None):
    c = crumbs_html(crumbs, lang) if crumbs else ""
    b = f'<span class="zc-badge {badge[0]}" style="margin-left:12px">{e(badge[1])}</span>' if badge else ""
    s = f'<p class="zc-slogan">{e(slogan)}</p>' if slogan else ""
    return f'''<section class="zc-hero"><div class="wrap">{c}
<span class="eyebrow" style="margin-top:18px">{e(eyebrow)}</span>{b}
<h1>{e(h1)}</h1>{s}
<p class="lead">{e(lead)}</p>
{btns(ctas)}
</div></section>'''


def section(eyebrow, h2, inner, intro=None, sid=None, alt=False):
    i = f'<p class="zc-intro">{e(intro)}</p>' if intro else ""
    return f'''<section{f' id="{sid}"' if sid else ""}{' class="zc-alt"' if alt else ""}><div class="wrap">
<span class="eyebrow">{e(eyebrow)}</span>
<h2 class="zc-h2">{e(h2)}</h2>{i}
{inner}
</div></section>'''


def card(title, text=None, items=None, badge=None, kicker=None, href=None, more=None, extra="", attrs=""):
    b = f'<span class="zc-badge {badge[0]}">{e(badge[1])}</span>' if badge else ""
    k = f'<span class="zc-kicker">{e(kicker)}</span>' if kicker else ""
    t = f"<p>{e(text)}</p>" if text else ""
    l = ("<ul>" + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>") if items else ""
    m = f'<span class="zc-more">{e(more)} →</span>' if more else ""
    tag = "a" if href else "div"
    hr = f' href="{href}"' if href else ""
    return f'<{tag} class="zc-card"{hr}{attrs}>{b}{k}<h3>{e(title)}</h3>{t}{l}{extra}{m}</{tag}>'


def grid(cards, cls=""):
    return f'<div class="zc-grid {cls}">' + "".join(cards) + "</div>"


def faq(qa, lang):
    return section("FAQ" if lang == "en" else "Questions fréquentes", "Frequently asked questions" if lang == "en" else "Questions fréquentes",
                   '<div class="zc-faq">' + "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in qa) + "</div>")


def cta_band(lang, title=None, text=None):
    if lang == "fr":
        return f'''<section class="cta-section"><div class="wrap">
<h2>{e(title or "Transformez votre entreprise avec l'IA")}</h2>
<p>{e(text or "Échangez avec un architecte ZirconAI ou laissez Victor vous orienter vers le bon produit, le bon agent ou la bonne expertise.")}</p>
<div class="cta-buttons"><a class="btn filled" href="ai-team.html#victor" data-talk-victor>Parler à Victor</a><a class="btn" href="contact.html">Nous contacter</a></div>
</div></section>'''
    return f'''<section class="cta-section"><div class="wrap">
<h2>{e(title or "Transform Your Business With AI")}</h2>
<p>{e(text or "Talk to a ZirconAI architect, or let Victor guide you to the right product, agent or expertise.")}</p>
<div class="cta-buttons"><a class="btn filled" href="en-ai-team.html#victor" data-talk-victor>Talk to Victor</a><a class="btn" href="en-contact.html">Contact us</a></div>
</div></section>'''


L = lambda pair, lang: pair[0] if lang == "fr" else pair[1]


# ------------------------------------------------------------------ shared blocks
def pillars(lang):
    P = [(("Produits SaaS intelligents", "Intelligent SaaS Products"), ("ZirconAI conçoit, publie, exploite et maintient ses propres produits SaaS : Smart Tower Project, GrowthAI, ZirconAI Migration, Intelligence SaaS Control Tower, DOCYRA AI et ZirconAI Academy.", "ZirconAI designs, publishes, operates and maintains its own SaaS products: Smart Tower Project, GrowthAI, ZirconAI Migration, Intelligence SaaS Control Tower, DOCYRA AI and ZirconAI Academy."), ("produits.html", "en-smart-tower.html")),
         (("Agents IA propriétaires & intelligence connectée", "Proprietary AI Agents & Connected Intelligence"), ("Une équipe de 14 agents spécialisés, orchestrés par Victor, avec des rôles, des Skills, des outils et des permissions définis.", "A team of 14 specialised agents orchestrated by Victor, with defined roles, Skills, tools and permissions."), ("ai-team.html", "en-ai-team.html")),
         (("AI Skills : conception, optimisation, maintenance", "AI Skills Engineering, Optimization & Maintenance"), ("Des capacités spécialisées qui donnent aux modèles d'IA des méthodes, des connaissances et des outils — dont la maîtrise des coûts et des tokens.", "Specialised capabilities that give AI models methods, knowledge and tools — including cost and token control."), ("ai-skills.html", "en-ai-cost-intelligence.html")),
         (("Transformation IA & migration intelligente", "Enterprise AI Transformation & Intelligent Migration"), ("De l'IT traditionnelle à l'organisation intelligente, connectée et propulsée par l'IA, de bout en bout.", "From traditional IT to intelligent, connected, AI-powered organisations, end to end."), ("transformation-ia.html", "transformation-ia.html"))]
    cards = []
    for i, (t, d, u) in enumerate(P):
        cards.append(card(L(t, lang), L(d, lang), href=L(u, lang), more="Découvrir" if lang == "fr" else "Discover",
                          extra="", kicker=None, attrs=' data-pillar').replace('<h3>', f'<div class="zc-num">0{i + 1}</div><h3>', 1))
    return grid(cards)


def product_cards(lang, link_key=None):
    out = []
    for key in ("tower", "growth", "migration", "control", "docyra", "academy"):
        p = PRODUCTS[key]
        st = "st-available" if p["status"] == "available" else "st-soon"
        slug = p["fr_slug"] if lang == "fr" else p["en_slug"]
        if key == "tower":
            ctas = [(L(("Essayer gratuitement Smart Tower", "Try Smart Tower for free"), lang), TOWER), (L(("Découvrir Smart Tower", "Discover Smart Tower"), lang), slug)]
        elif key == "growth":
            ctas = [(L(("Accéder à GrowthAI", "Open GrowthAI"), lang), GROWTH), (L(("Découvrir GrowthAI", "Discover GrowthAI"), lang), slug)]
        elif key == "docyra":
            ctas = [(L(("Découvrir DOCYRA AI", "Discover DOCYRA AI"), lang), slug), (L(("Rejoindre la liste d'attente", "Join Waiting List"), lang), ("contact.html" if lang == "fr" else "en-contact.html") + "?interet=DOCYRA%20AI")]
        elif key == "control":
            ctas = [(L(("Découvrir la Control Tower", "Discover the Control Tower"), lang), slug), (L(("Rejoindre la bêta", "Join the beta"), lang), ("contact.html" if lang == "fr" else "en-contact.html") + "?interet=SaaS%20Control%20Tower")]
        elif key == "migration":
            ctas = [(L(("Découvrir ZirconAI Migration", "Discover ZirconAI Migration"), lang), slug), (L(("Être informé du lancement", "Get launch updates"), lang), ("contact.html" if lang == "fr" else "en-contact.html") + "?interet=ZirconAI%20Migration")]
        else:
            ctas = [(L(("Découvrir l'Academy", "Discover the Academy"), lang), slug), (L(("Être informé du lancement", "Get launch updates"), lang), ("contact.html" if lang == "fr" else "en-contact.html") + "?interet=ZirconAI%20Academy")]
        label = L(p["release"], lang) if p.get("release") else L(PSTATUS[p["status"]], lang) + (L((" · Essai gratuit", " · Free trial"), lang) if key == "tower" else "")
        out.append(f'''<div class="zc-card zc-product"><span class="zc-badge {st}">{e(label)}</span>
<span class="zc-kicker">{e(L(p["cat"], lang))}</span><h3 style="font-size:26px">{e(p["name"])}</h3>
<p style="color:#E7C468;font-family:Fraunces,serif;font-style:italic">{e(L(p["pos"], lang))}</p><p>{e(L(p["msg"], lang))}</p>{btns(ctas)}</div>''')
    return grid(out, "cols-3")


def agents_json(lang):
    data = [{"id": a["id"], "name": a["name"].title() if False else a["name"], "role": L(a["role"], lang), "quote": L(a["quote"], lang) if a["quote"] else None,
             "desc": L(a["desc"], lang), "caps": L(a["caps"], lang), "skills": a["skills"], "tools": L(a["tools"], lang),
             "collab": a["collab"], "status": a["status"], "statusLabel": L(STATUS_LABEL[a["status"]], lang)} for a in AGENTS]
    return '<script type="application/json" id="zc-agents-data">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def agents_grid(lang):
    cards = []
    for a in AGENTS:
        lead = a["id"] == "victor"
        st = {"available": "st-available", "busy": "st-busy", "offline": "st-offline", "soon": "st-soon"}[a["status"]]
        extra = f'<span class="r" style="max-width:420px">{e(L(a["desc"], lang))}</span>' if lead else ""
        cards.append(f'''<button type="button" class="zc-agent{" lead" if lead else ""}" data-agent="{a["id"]}" aria-haspopup="dialog">{portrait(a)}<span style="display:flex;flex-direction:column;gap:6px;align-items:{"flex-start" if lead else "center"}">
<b>{e(a["name"])}</b><span class="r">{e(L(a["role"], lang))}</span><span class="zc-badge {st}">{e(L(STATUS_LABEL[a["status"]], lang))}</span>{extra}</span></button>''')
    return '<div class="zc-agents">' + "".join(cards) + "</div>" + agents_json(lang)


def network(lang):
    import math
    cx, cy, R = 300, 230, 175
    others = [a for a in AGENTS if a["id"] != "victor"]
    active = {"nathalie", "rodolphe", "saphir"}
    lines, nodes = [], []
    pos = {}
    for i, a in enumerate(others):
        ang = -math.pi / 2 + i * 2 * math.pi / len(others)
        x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
        pos[a["id"]] = (x, y)
        st = ' data-steps="3,4,5"' if a["id"] in active else ""
        lines.append(f'<line class="ln" x1="{cx}" y1="{cy}" x2="{x:.0f}" y2="{y:.0f}"{st.replace("3,4,5", "3,4")}/>')
        nodes.append(f'<g class="nd"{st.replace("3,4,5", "4,5")}><circle cx="{x:.0f}" cy="{y:.0f}" r="27"/><text x="{x:.0f}" y="{y + 3.5:.0f}" style="font-size:{9 if len(a["name"]) > 6 else 10.5}px">{e(a["name"])}</text></g>')
    # agent-to-agent exchange (step 5)
    (x1, y1), (x2, y2), (x3, y3) = pos["nathalie"], pos["rodolphe"], pos["saphir"]
    lines.append(f'<path class="ln" data-steps="5" fill="none" d="M{x1:.0f} {y1:.0f} Q{cx} {cy - 60} {x2:.0f} {y2:.0f}"/>')
    lines.append(f'<path class="ln" data-steps="5" fill="none" d="M{x2:.0f} {y2:.0f} Q{cx + 60} {cy} {x3:.0f} {y3:.0f}"/>')
    user = L(("Utilisateur", "User"), lang)
    svg = f'''<svg viewBox="0 0 600 470" role="img" aria-label="{e(L(("Victor au centre, connecté aux 13 agents spécialisés", "Victor at the centre, connected to the 13 specialised agents"), lang))}">
<line class="ln" data-steps="1,7" x1="300" y1="455" x2="300" y2="262"/>
{"".join(lines)}{"".join(nodes)}
<g class="nd" data-steps="1,7"><circle cx="300" cy="455" r="0"/></g>
<g class="nd" data-steps="2,3,6"><circle cx="{cx}" cy="{cy}" r="36"/><text x="{cx}" y="{cy + 4}" style="font-size:13px;fill:#E7C468">VICTOR</text></g>
<g class="nd" data-steps="1,7"><rect x="250" y="438" width="100" height="28" rx="14" fill="#0E212B" stroke="#3C8C8C"/><text x="300" y="456">{e(user)}</text></g>
</svg>'''
    steps = L((["L'utilisateur soumet une demande.", "Victor analyse la demande.", "Victor identifie les agents adaptés.", "Les agents spécialisés exécutent leurs tâches.", "Les agents échangent les informations autorisées.", "Victor consolide les résultats.", "L'utilisateur reçoit une réponse structurée."],
               ["User submits a request.", "Victor analyzes the request.", "Victor identifies the appropriate agents.", "Specialized agents execute their tasks.", "Agents exchange authorized information.", "Victor consolidates the results.", "User receives a structured response."]), lang)
    tag = L(("Démonstration illustrative — animation, pas une exécution réelle", "Illustrative demonstration — animation, not a real execution"), lang)
    return f'''<div class="zc-net"><div>{svg}</div><div><span class="zc-demo-tag">{e(tag)}</span>
<ol class="zc-steps">{"".join(f"<li>{e(s)}</li>" for s in steps)}</ol>
<button class="btn zc-net-play" type="button" style="margin-top:16px">{e(L(("Lancer la démonstration", "Play the demo"), lang))}</button></div></div>'''


def dashboard(lang):
    fr = lang == "fr"
    k = [("Dépenses IA du mois" if fr else "Monthly AI spend", "4 820 €" if fr else "€4,820", "80 % du budget" if fr else "80% of budget"),
         ("Budget mensuel" if fr else "Monthly budget", "6 000 €" if fr else "€6,000", "Seuil d'alerte : 85 %" if fr else "Alert threshold: 85%"),
         ("Tokens consommés" if fr else "Tokens consumed", "182 M", "−23 % après optimisation" if fr else "−23% after optimisation"),
         ("Prévision fin de mois" if fr else "Month-end forecast", "5 640 €" if fr else "€5,640", "Dans le budget" if fr else "Within budget")]
    kpis = "".join(f'<div class="zc-kpi"><span>{e(a)}</span><b>{e(b)}</b><i style="color:#9fd3d3">{e(c)}</i></div>' for a, b, c in k)

    def bars(title, rows):
        mx = max(v for _, v in rows)
        r = "".join(f'<div class="zc-bar"><span>{e(n)}</span><span class="t"><i style="width:{v / mx * 100:.0f}%"></i></span><span>{v:,} €'.replace(",", " ") + "</span></div>" for n, v in rows)
        return f'<div class="zc-card"><h3 style="font-size:16px">{e(title)}</h3><div class="zc-bars">{r}</div></div>'
    cols = (bars("Coût par fournisseur" if fr else "Cost per provider", [("Fournisseur A" if fr else "Provider A", 2140), ("Fournisseur B" if fr else "Provider B", 1380), ("Fournisseur C" if fr else "Provider C", 760), ("Modèle local" if fr else "Local model", 540)]) +
            bars("Coût par modèle" if fr else "Cost per model", [("Grand modèle" if fr else "Large model", 2610), ("Modèle moyen" if fr else "Medium model", 1290), ("Petit modèle" if fr else "Small model", 380), ("LLM local", 540)]) +
            bars("Coût par agent" if fr else "Cost per agent", [("Victor", 1480), ("Samantha", 1120), ("Inès", 890), ("Nathalie", 760), ("Autres" if fr else "Others", 570)]) +
            bars("Coût par projet" if fr else "Cost per project", [("Projet Alpha" if fr else "Project Alpha", 1950), ("Projet Beta" if fr else "Project Beta", 1420), ("Support interne" if fr else "Internal support", 900), ("R&D", 550)]))
    alerts = (f'<div class="zc-card"><h3 style="font-size:16px">{"Alertes budgétaires" if fr else "Budget alerts"}</h3>'
              f'<div class="zc-alert w">{"Le projet Alpha a atteint 92 % de son budget IA mensuel." if fr else "Project Alpha has reached 92% of its monthly AI budget."}</div>'
              f'<div class="zc-alert w">{"Consommation anormale détectée sur un workflow de résumé (+41 % en 24 h)." if fr else "Abnormal consumption on a summarisation workflow (+41% in 24h)."}</div>'
              f'<div class="zc-alert o">{"Budget global dans la trajectoire prévue." if fr else "Overall budget on track."}</div></div>')
    opps = (f'<div class="zc-card"><h3 style="font-size:16px">{"Opportunités d\'optimisation" if fr else "Optimisation opportunities"}</h3><ul>'
            + "".join(f"<li>{e(x)}</li>" for x in (["Router 38 % des requêtes simples vers un modèle plus petit", "Résumer l'historique des conversations au-delà de 20 échanges", "Mettre en cache les réponses aux questions fréquentes", "Traiter les documents sensibles avec le modèle local"] if fr else
                                                     ["Route 38% of simple requests to a smaller model", "Summarise conversation history beyond 20 turns", "Cache answers to frequent questions", "Process sensitive documents with the local model"]))
            + "</ul></div>")
    perf = (f'<div class="zc-card"><h3 style="font-size:16px">{"Indicateurs de performance des modèles" if fr else "Model performance indicators"}</h3><ul>'
            + "".join(f"<li>{e(x)}</li>" for x in (["Latence médiane : 1,4 s", "Taux d'erreur : 0,6 %", "Coût moyen par requête : 0,012 €", "Taux de repli vers un autre fournisseur : 2,1 %"] if fr else
                                                     ["Median latency: 1.4 s", "Error rate: 0.6%", "Average cost per request: €0.012", "Fallback rate to another provider: 2.1%"]))
            + "</ul></div>")
    banner = "Données synthétiques de démonstration — aucun chiffre réel d'utilisation" if fr else "Synthetic demonstration data — no real usage figures"
    return f'''<div class="zc-dash" role="figure" aria-label="{e(banner)}"><div class="zc-dash-banner"><strong style="font-family:Fraunces,serif;font-size:20px">AI Cost Intelligence Dashboard</strong><span class="zc-demo-tag" style="margin:0">{e(banner)}</span></div>
<div class="zc-kpis">{kpis}</div><div class="zc-dash-cols">{cols}{alerts}{opps}{perf}</div></div>'''


def cost_skills(lang):
    cards = []
    for i, (sid, name, purpose, caps) in enumerate(COST_SKILLS):
        letter = "ABCDEF"[i]
        cards.append(f'<div class="zc-card" id="{sid}"><span class="zc-kicker">{letter} · {e(L(purpose, lang))}</span><h3>{e(name)}</h3><ul>' +
                     "".join(f"<li>{e(c)}</li>" for c in L(caps, lang)) + "</ul></div>")
    return grid(cards, "cols-3")


def product_features(p, lang):
    cards = [card(L(g, lang), items=[L(x, lang) for x in items]) for g, items in p["groups"]]
    return grid(cards)


# ================================================================== PAGES
built = []

EXPERTISE = [
    (("Stratégie & conseil IA", "AI strategy & advisory"), ("Maturité IA, cas d'usage, feuille de route, adoption.", "AI maturity, use cases, roadmap, adoption."), "transformation-ia.html#strategie"),
    (("Architecture IA", "AI architecture"), ("Architecture d'entreprise, multi-agent, hybride, intégration des LLM.", "Enterprise, multi-agent and hybrid architecture, LLM integration."), "transformation-ia.html#architecture"),
    (("Agents IA & automatisation", "AI agents & automation"), ("Agents spécialisés, orchestration, automatisation des processus.", "Specialised agents, orchestration, process automation."), "ai-team.html"),
    (("AI Skills & coûts de l'IA", "AI Skills & AI costs"), ("Skills sur mesure, optimisation des tokens, routage des modèles, budgets.", "Custom Skills, token optimisation, model routing, budgets."), "ai-skills.html"),
    (("IA locale, privée & cloud", "Local, private & cloud AI"), ("LLM on-premise, souveraineté des données, Azure, AWS, Google Cloud.", "On-premise LLMs, data sovereignty, Azure, AWS, Google Cloud."), "transformation-ia.html#ia-locale"),
    (("Intégration & migration", "Integration & migration"), ("Connecteurs, API, migration des données et applications, RAG.", "Connectors, APIs, data and application migration, RAG."), "migration-intelligente.html"),
    (("Sécurité & gouvernance de l'IA", "AI security & governance"), ("Protection des données, injection de prompt, RGPD, AI Act.", "Data protection, prompt injection, GDPR, AI Act."), "security.html"),
    (("Produits SaaS & formation", "SaaS products & training"), ("Smart Tower (essai gratuit), GrowthAI, ZirconAI Migration et SaaS Control Tower (janv. 2027), DOCYRA AI et ZirconAI Academy.", "Smart Tower (free trial), GrowthAI, ZirconAI Migration and SaaS Control Tower (Jan 2027), DOCYRA AI and ZirconAI Academy."), "produits.html"),
]


def expertise(lang):
    return grid([card(L(t, lang), L(d, lang), href=u, more="Découvrir" if lang == "fr" else "Discover") for t, d, u in EXPERTISE])


# ---------------- HOME FR
home_faq = [
    ("Qu'est-ce que ZirconAI ?", "ZirconAI est une entreprise technologique spécialisée en intelligence artificielle, basée à Paris. Elle intervient sur tout ce qui entoure l'IA : stratégie, architecture, agents IA, AI Skills, IA locale et cloud, automatisation, intégration, migration, sécurité, maîtrise des coûts et formation. Elle édite aussi ses propres produits SaaS : Smart Tower Project, GrowthAI, ZirconAI Migration, Intelligence SaaS Control Tower, DOCYRA AI et ZirconAI Academy."),
    ("Peut-on essayer Smart Tower gratuitement ?", f"Oui, ZirconAI offre un essai gratuit de Smart Tower Project, sa plateforme de gestion de projet propulsée par l'IA : {TOWER}"),
    ("Quels produits ZirconAI propose-t-elle ?", "Six produits : Smart Tower Project, plateforme de gestion de projet propulsée par l'IA (disponible, essai gratuit) ; GrowthAI, SaaS de SEO, GEO et prospection (disponible) ; ZirconAI Migration, migration de données et documents avec suivi en temps réel (disponible le 3 janvier 2027) ; Intelligence SaaS Control Tower, pilotage des IA de développement sur des SaaS existants (bêta, publication le 3 janvier 2027) ; DOCYRA AI, gestion documentaire intelligente (bientôt disponible) ; ZirconAI Academy, plateforme de formation à l'IA (bientôt disponible)."),
    ("Qui est Victor ?", "Victor est l'orchestrateur IA en chef de ZirconAI : il analyse une demande, sélectionne les agents spécialisés adaptés et consolide leurs résultats. Sur ce site, Victor est disponible en mode accueil pour vous orienter."),
    ("Comment ZirconAI aide-t-elle à maîtriser les coûts de l'IA ?", "Avec des AI Skills dédiées : gestion des budgets IA, optimisation des tokens, routage intelligent entre modèles, prévision des dépenses, gestion du contexte et analyse de la performance des fournisseurs."),
    ("Comment contacter ZirconAI ?", f"Par le formulaire de la page Contact ou par e-mail à {MAIL}."),
]
body = hero("ZirconAI · Tout l'écosystème de l'IA", "L'IA de bout en bout : SaaS intelligents, agents IA et transformation des entreprises",
            "Stratégie et architecture IA, agents IA, AI Skills, IA locale et cloud, automatisation, intégration, migration, sécurité, maîtrise des coûts et formation : ZirconAI couvre tout ce qui entoure l'intelligence artificielle — et conçoit ses propres produits SaaS intelligents.",
            [("Parler à Victor", "ai-team.html#victor", "victor"), ("Essayer Smart Tower gratuitement", TOWER)],
            slogan="Intelligence Engineered. Automation Reimagined.")
body += section("Expertise IA à 360°", "Tout ce qui entoure l'IA, sous un même toit", expertise("fr"),
                intro="Les produits SaaS ne sont qu'une partie de notre métier : ZirconAI accompagne les entreprises sur l'ensemble de leurs projets d'intelligence artificielle, du conseil à l'exploitation.")
body += section("Quatre piliers", "Une entreprise technologique de l'IA, pas une simple agence", pillars("fr"),
                intro="ZirconAI possède et exploite ses propres logiciels intelligents et développe des capacités IA propriétaires, sur quatre piliers complémentaires.", alt=True)
body += section("Produits", "Le catalogue officiel ZirconAI", product_cards("fr"),
                intro="Six produits SaaS intelligents, conçus et exploités par ZirconAI. Smart Tower (essai gratuit) et GrowthAI sont disponibles ; ZirconAI Migration et la SaaS Control Tower arrivent le 3 janvier 2027.")
body += section("Équipe IA", "Rencontrez la main-d'œuvre intelligente de ZirconAI",
                agents_grid("fr") + btns([("Voir toute l'équipe IA", "ai-team.html"), ("Parler à Victor", "ai-team.html#victor", "victor")]),
                intro="Des agents spécialisés, configurés avec des rôles, des Skills, des outils et des permissions, qui collaborent sous l'orchestration de Victor.")
body += section("AI Cost Intelligence", "Maîtrisez vos coûts IA. Optimisez chaque token.",
                grid([card(n, L(p, "fr"), href="ai-cost-intelligence.html#" + sid) for sid, n, p, _ in COST_SKILLS], "cols-3") +
                btns([("Optimiser vos coûts IA", "ai-cost-intelligence.html"), ("Explorer AI Cost Intelligence", "ai-cost-intelligence.html#dashboard")]),
                intro="ZirconAI développe des Skills et des capacités d'orchestration qui aident les entreprises à suivre, contrôler et optimiser leur consommation d'IA sur plusieurs modèles et fournisseurs.", alt=True)
body += section("Transformation IA", "Faites de votre organisation une entreprise propulsée par l'IA",
                grid([card(L(t, "fr"), items=items[:4], href="transformation-ia.html#" + sid) for sid, t, items in TRANSFO], "cols-3") +
                btns([("Découvrir la migration intelligente", "migration-intelligente.html")]))
body += section("Success stories mondiales", "Comment les grandes organisations adoptent l'IA",
                grid([card(c["company"], c["theme"], kicker="Étude de cas technologique mondiale — analyse indépendante", href="etudes-de-cas.html#" + c["company"].lower().replace(" ", "-"), more="Lire l'analyse") for c in CASES], "cols-3") +
                '<p class="zc-note">Ces organisations ne sont pas clientes de ZirconAI. Analyses indépendantes fondées sur des sources publiques.</p>', alt=True)
body += section("Témoignages clients", "Votre histoire de transformation pourrait être la prochaine",
                '<p class="zc-intro">Nous publierons ici uniquement des témoignages réels, avec l\'autorisation de nos clients.</p>' + btns([("Démarrer votre transformation IA", "contact.html?interet=AI%20Transformation"), ("Nos réalisations", "/success-stories"), ("Témoignages", "/temoignages")]))
body += faq(home_faq, "fr") + cta_band("fr")
web = {"@context": "https://schema.org", "@type": "WebSite", "@id": BASE + "#website", "name": "ZirconAI Technology", "alternateName": "ZirconAI", "url": BASE, "inLanguage": ["fr-FR", "en"], "publisher": {"@id": BASE + "#organization"}}
built.append(page("index.html", "fr", "ZirconAI | Expert IA : SaaS intelligents, agents IA & transformation IA",
                  "ZirconAI couvre tout ce qui entoure l'IA : stratégie, architecture, agents IA, AI Skills, IA locale et cloud, migration, sécurité et coûts de l'IA. Essayez gratuitement Smart Tower, notre SaaS de gestion de projet IA.",
                  body, None, [web, faq_ld(home_faq)], alt="en.html"))

# ---------------- HOME EN
en_faq = [
    ("What is ZirconAI?", "ZirconAI is a Paris-based artificial intelligence technology company. It covers everything around AI: strategy, architecture, AI agents, AI Skills, local and cloud AI, automation, integration, migration, security, cost control and training — and it publishes its own SaaS products: Smart Tower Project, GrowthAI, ZirconAI Migration, Intelligence SaaS Control Tower, DOCYRA AI and ZirconAI Academy."),
    ("Can I try Smart Tower for free?", f"Yes, ZirconAI offers a free trial of Smart Tower Project, its AI-powered project management platform: {TOWER}"),
    ("Which products does ZirconAI offer?", "Smart Tower Project, an AI-powered project management platform (available); DOCYRA AI, intelligent document management (coming soon); and ZirconAI Academy, an AI learning platform (coming soon)."),
    ("Who is Victor?", "Victor is ZirconAI's Chief AI Orchestrator: he analyses a request, selects the right specialised agents and consolidates their results. On this website, Victor is available as a concierge to guide you."),
    ("How does ZirconAI help control AI costs?", "With dedicated AI Skills: AI budget management, token optimisation, intelligent model routing, cost forecasting, context management and provider performance analysis."),
]
body = hero("ZirconAI · The whole AI ecosystem", "End-to-End AI: Intelligent SaaS, AI Agents and Enterprise Transformation",
            "AI strategy and architecture, AI agents, AI Skills, local and cloud AI, automation, integration, migration, security, cost control and training: ZirconAI covers everything around artificial intelligence — and builds its own intelligent SaaS products.",
            [("Talk to Victor", "en-ai-team.html#victor", "victor"), ("Try Smart Tower for free", TOWER)],
            slogan="Intelligence Engineered. Automation Reimagined.", lang="en")
body += section("360° AI expertise", "Everything around AI, under one roof", expertise("en"),
                intro="SaaS products are only part of what we do: ZirconAI supports companies across their whole artificial intelligence journey, from advisory to operations.")
body += section("Four pillars", "An AI technology company, not just an agency", pillars("en"), alt=True,
                intro="ZirconAI owns and operates its own intelligent software products and develops proprietary AI capabilities.")
body += section("Products", "The official ZirconAI catalogue", product_cards("en"))
body += section("AI Team", "Meet the ZirconAI Intelligent Workforce", agents_grid("en") + btns([("Meet all agents", "en-ai-team.html"), ("Talk to Victor", "en-ai-team.html#victor", "victor")]),
                intro="Specialised agents configured with roles, Skills, tools and permissions, collaborating under Victor's orchestration.")
body += section("AI Cost Intelligence", "Control Your AI Costs. Maximize Every Token.",
                grid([card(n, L(p, "en"), href="en-ai-cost-intelligence.html#" + sid) for sid, n, p, _ in COST_SKILLS], "cols-3") +
                btns([("Optimize Your AI Costs", "en-ai-cost-intelligence.html"), ("Explore AI Cost Intelligence", "en-ai-cost-intelligence.html#dashboard")]), alt=True)
body += faq(en_faq, "en") + cta_band("en")
web_en = dict(web); web_en["@id"] = BASE + "en.html#website"; web_en["url"] = BASE + "en.html"
built.append(page("en.html", "en", "ZirconAI | End-to-End AI: Intelligent SaaS, AI Agents & Enterprise AI Transformation",
                  "ZirconAI covers everything around AI: strategy, architecture, AI agents, AI Skills, local and cloud AI, migration, security and AI costs. Try Smart Tower, our AI project management SaaS, for free.",
                  body, [("Home", "en.html")], [faq_ld(en_faq)], alt="index.html"))

# ---------------- PRODUCTS catalogue
body = hero("Produits", "Six produits SaaS intelligents, conçus et exploités par ZirconAI",
            "Smart Tower Project (avec essai gratuit) et GrowthAI sont disponibles. ZirconAI Migration et Intelligence SaaS Control Tower (en bêta) seront disponibles le 3 janvier 2027. DOCYRA AI et ZirconAI Academy sont en préparation : nous n'annonçons ni date de lancement ni fonctionnalité qui ne soit pas encore opérationnelle.",
            [("Découvrir Smart Tower", "smart-tower.html"), ("Nous contacter", "contact.html")], crumbs=[("Accueil", "index.html"), ("Produits", None)])
body += section("Catalogue", "Le catalogue officiel", product_cards("fr"))
body += cta_band("fr")
items = {"@context": "https://schema.org", "@type": "ItemList", "name": "Produits ZirconAI", "itemListElement": [
    {"@type": "ListItem", "position": i + 1, "name": PRODUCTS[k]["name"], "url": BASE + PRODUCTS[k]["fr_slug"]} for i, k in enumerate(("tower", "growth", "migration", "control", "docyra", "academy"))]}
built.append(page("produits.html", "fr", "Produits SaaS intelligents ZirconAI — Smart Tower, GrowthAI, DOCYRA AI, ZirconAI Academy",
                  "Le catalogue officiel ZirconAI : Smart Tower Project (gestion de projet IA, essai gratuit), GrowthAI (SEO, GEO et prospection), DOCYRA AI (gestion documentaire IA, bientôt) et ZirconAI Academy (formation IA, bientôt).",
                  body, [("Accueil", "index.html"), ("Produits", "produits.html")], [items], active="produits"))


# ---------------- PRODUCT PAGES
def product_page(key, lang):
    p = PRODUCTS[key]
    fr = lang == "fr"
    slug, alt = (p["fr_slug"], p["en_slug"]) if fr else (p["en_slug"], p["fr_slug"])
    st = ("st-available", L(PSTATUS["available"], lang) + (L((" · Essai gratuit", " · Free trial"), lang) if key == "tower" else "")) if p["status"] == "available" else ("st-soon", L(p["release"], lang) if p.get("release") else L(PSTATUS["soon"], lang))
    contact = "contact.html" if fr else "en-contact.html"
    if key == "tower":
        ctas = [(L(("Essayer gratuitement Smart Tower", "Try Smart Tower for free"), lang), TOWER), (L(("Explorer les fonctionnalités", "Explore Features"), lang), "#fonctionnalites")]
    elif key == "growth":
        ctas = [(L(("Accéder à GrowthAI", "Open GrowthAI"), lang), GROWTH), (L(("Demander une démo", "Request a demo"), lang), contact + "?interet=GrowthAI")]
    elif key == "docyra":
        ctas = [(L(("Rejoindre la liste d'attente", "Join Waiting List"), lang), contact + "?interet=DOCYRA%20AI"), (L(("Découvrir les fonctionnalités prévues", "Discover planned features"), lang), "#fonctionnalites")]
    elif key == "control":
        ctas = [(L(("Rejoindre la bêta", "Join the beta"), lang), contact + "?interet=SaaS%20Control%20Tower"), (L(("Voir comment ça marche", "See how it works"), lang), "#fonctionnement")]
    elif key == "migration":
        ctas = [(L(("Être informé du lancement", "Get launch updates"), lang), contact + "?interet=ZirconAI%20Migration"), (L(("Découvrir les fonctionnalités prévues", "Discover planned features"), lang), "#fonctionnalites")]
    else:
        ctas = [(L(("Être informé du lancement", "Get launch updates"), lang), contact + "?interet=ZirconAI%20Academy"), (L(("Voir les thèmes de formation", "See training topics"), lang), "#themes")]
    crumbs = [(L(("Accueil", "Home"), lang), "index.html" if fr else "en.html"), (L(("Produits", "Products"), lang), "produits.html" if fr else None), (p["name"], None)]
    if not fr:
        crumbs = [crumbs[0], crumbs[2]]
    body = hero(L(p["cat"], lang), p["name"] + " — " + L(p["pos"], lang), L(p["desc"], lang), ctas, crumbs=crumbs, lang=lang, badge=st, slogan=L(p["msg"], lang))
    feat_title = L(("Fonctionnalités", "Features"), lang) if p["status"] == "available" else L(("Fonctionnalités prévues", "Planned features"), lang)
    note_txt = ((p["release"][0] + " : ces fonctionnalités décrivent la version prévue au lancement.", p["release"][1] + ": these features describe the version planned for launch.") if p.get("release")
                else ("Produit en préparation : ces fonctionnalités décrivent la feuille de route et ne sont pas encore disponibles. Aucune date de lancement n’est annoncée.", "Product in preparation: these features describe the roadmap and are not available yet. No launch date has been announced."))
    note = "" if p["status"] == "available" else f'<p class="zc-note">{e(L(note_txt, lang))}</p>'
    body += f'<div id="fonctionnalites"></div>' + section(feat_title, L((f"Ce que fait {p['name']}", f"What {p['name']} does"), lang) if p["status"] == "available" else L((f"Ce que {p['name']} apportera", f"What {p['name']} will bring"), lang), product_features(p, lang) + note)
    if p.get("workflow"):
        steps = "".join(f"<li><b>{e(L(t, lang))}</b> — {e(L(d, lang))}</li>" for t, d in p["workflow"])
        body += section(L(("Fonctionnement", "How it works"), lang), L(("De la demande d'évolution à la livraison", "From change request to delivery"), lang),
                        f'<ol class="zc-workflow">{steps}</ol>', sid="fonctionnement", alt=True)
    if key == "academy":
        body += section(L(("Thèmes", "Topics"), lang), L(("Les thèmes de formation", "Training topics"), lang),
                        '<ul class="zc-feats">' + "".join(f"<li>{e(t)}</li>" for t in p["topics"]) + "</ul>", sid="themes", alt=True)
    if key == "tower":
        body += section(L(("Essai gratuit", "Free trial"), lang), L(("Essayez Smart Tower gratuitement", "Try Smart Tower for free"), lang),
                        f'<p class="zc-intro">{e(L(("ZirconAI vous offre un essai gratuit de Smart Tower Project : créez votre espace, invitez votre équipe et pilotez votre premier projet avec l’IA.", "ZirconAI offers you a free trial of Smart Tower Project: create your workspace, invite your team and run your first project with AI."), lang))}</p>' +
                        btns([(L(("Démarrer l'essai gratuit", "Start the free trial"), lang), TOWER), (L(("Demander une démo", "Request a demo"), lang), contact + "?interet=Smart%20Tower")]), sid="essai", alt=True)
        body += section(L(("Équipe IA", "AI team"), lang), L(("Des agents IA intégrés au cycle de vie du projet", "AI agents across the project lifecycle"), lang),
                        grid([card("Nathalie", L(("Cheffe de projet IA : planification, jalons, risques, reporting.", "AI Project Manager: planning, milestones, risks, reporting."), lang)),
                              card("Victor", L(("Orchestrateur : délègue aux agents spécialisés et consolide.", "Orchestrator: delegates to specialised agents and consolidates."), lang)),
                              card("Raphaël & Samantha", L(("Supervision technique, tests et QA pour les projets logiciels.", "Technical supervision, testing and QA for software projects."), lang))]) +
                        btns([(L(("Rencontrer l'équipe IA", "Meet the AI team"), lang), "ai-team.html" if fr else "en-ai-team.html")]), alt=True)
    if key == "docyra":
        body += section(L(("Pour qui", "Who it is for"), lang), L(("Conçu pour les organisations à forte intensité documentaire", "Built for document-intensive organisations"), lang),
                        grid([card(L(("Directions juridiques et financières", "Legal and finance teams"), lang), L(("Contrats, factures, pièces justificatives.", "Contracts, invoices, supporting documents."), lang)),
                              card(L(("Services administratifs et RH", "Administration and HR"), lang), L(("Dossiers, courriers, formulaires.", "Files, letters, forms."), lang)),
                              card(L(("Environnements Microsoft 365", "Microsoft 365 environments"), lang), L(("SharePoint, OneDrive et Teams comme point d'entrée.", "SharePoint, OneDrive and Teams as entry points."), lang))]), alt=True)
    qa = {
        "tower": [(L(("Qu'est-ce que Smart Tower Project ?", "What is Smart Tower Project?"), lang), L(("Smart Tower Project est la plateforme SaaS de ZirconAI pour gérer le cycle de vie complet de tout type de projet grâce à la collaboration entre humains et intelligence artificielle.", "Smart Tower Project is ZirconAI's SaaS platform for managing the full lifecycle of any project through collaboration between humans and AI."), lang)),
                  (L(("Smart Tower est-il disponible ?", "Is Smart Tower available?"), lang), L((f"Oui, la plateforme est accessible en ligne : {TOWER}", f"Yes, the platform is available online: {TOWER}"), lang)),
                  (L(("Peut-on essayer Smart Tower gratuitement ?", "Can I try Smart Tower for free?"), lang), L((f"Oui, ZirconAI vous offre un essai gratuit de Smart Tower. Créez votre accès sur {TOWER}", f"Yes, ZirconAI offers a free trial of Smart Tower. Get started at {TOWER}"), lang)),
                  (L(("Smart Tower gère-t-il les tests et la QA ?", "Does Smart Tower handle testing and QA?"), lang), L(("Oui, la gestion des tests et de la QA fait partie des fonctionnalités, avec le suivi du temps, des jalons et des risques.", "Yes, test and QA management is included, alongside time, milestone and risk tracking."), lang))],
        "growth": [(L(("Qu'est-ce que GrowthAI ?", "What is GrowthAI?"), lang), L((p["desc"][0], p["desc"][1]), lang)),
                   (L(("Quelle différence entre SEO et GEO ?", "What is the difference between SEO and GEO?"), lang), L(("Le SEO vise le classement dans les moteurs de recherche comme Google et Bing. Le GEO (Generative Engine Optimization) vise la visibilité et la citation de votre marque dans les réponses des assistants IA comme ChatGPT, Perplexity, Gemini ou Claude.", "SEO targets rankings in search engines such as Google and Bing. GEO (Generative Engine Optimization) targets your brand's visibility and citation in AI assistant answers such as ChatGPT, Perplexity, Gemini or Claude."), lang)),
                   (L(("Comment accéder à GrowthAI ?", "How do I access GrowthAI?"), lang), L((f"La plateforme est accessible en ligne : {GROWTH}", f"The platform is available online: {GROWTH}"), lang))],
        "migration": [(L(("Qu'est-ce que ZirconAI Migration ?", "What is ZirconAI Migration?"), lang), L((p["desc"][0], p["desc"][1]), lang)),
                      (L(("Quand ZirconAI Migration sera-t-il disponible ?", "When will ZirconAI Migration be available?"), lang), L(("ZirconAI Migration sera disponible le 3 janvier 2027. Vous pouvez demander à être informé du lancement via le formulaire de contact.", "ZirconAI Migration will be available on 3 January 2027. You can ask to be notified of the launch through the contact form."), lang)),
                      (L(("Quels systèmes ZirconAI Migration peut-il migrer ?", "Which systems can ZirconAI Migration migrate?"), lang), L(("L'outil s'appuie sur les API pour migrer des documents et des données depuis n'importe quel système vers un SaaS ou un composant cloud.", "The tool relies on APIs to migrate documents and data from any system to a SaaS or cloud component."), lang))],
        "control": [(L(("Qu'est-ce qu'Intelligence SaaS Control Tower ?", "What is Intelligence SaaS Control Tower?"), lang), L((p["desc"][0], p["desc"][1]), lang)),
                    (L(("Quand la Control Tower sera-t-elle disponible ?", "When will the Control Tower be available?"), lang), L(("Le produit est actuellement en bêta et sera publié le 3 janvier 2027. Vous pouvez demander à rejoindre la bêta via le formulaire de contact.", "The product is currently in beta and will launch on 3 January 2027. You can ask to join the beta through the contact form."), lang)),
                    (L(("Qui intervient dans le traitement d'une demande ?", "Who handles a change request?"), lang), L(("Victor analyse la demande, son assistant AMOA la compare avec l'existant et gère les évolutions, Victor contacte les développeurs et le tech lead, et le chef de projet assistant IA assure le suivi.", "Victor analyses the request, his AMOA assistant compares it with the existing product and manages the changes, Victor contacts the developers and the tech lead, and the AI project manager assistant tracks progress."), lang))],
        "docyra": [(L(("DOCYRA AI est-il disponible ?", "Is DOCYRA AI available?"), lang), L(("Pas encore. DOCYRA AI est en préparation et aucune date de lancement n'est annoncée. Vous pouvez rejoindre la liste d'attente.", "Not yet. DOCYRA AI is in preparation and no launch date has been announced. You can join the waiting list."), lang)),
                   (L(("Qu'est-ce que DOCYRA AI ?", "What is DOCYRA AI?"), lang), L((p["desc"][0], p["desc"][1]), lang))],
        "academy": [(L(("ZirconAI Academy est-elle disponible ?", "Is ZirconAI Academy available?"), lang), L(("Pas encore. La plateforme est en préparation ; les certifications ne seront proposées que lorsqu'elles seront effectivement disponibles.", "Not yet. The platform is in preparation; certifications will only be offered when they are actually available."), lang)),
                    (L(("Quels thèmes seront couverts ?", "Which topics will be covered?"), lang), ", ".join(p.get("topics", [])) + ".")],
    }[key]
    body += faq(qa, lang) + cta_band(lang)
    app = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": p["name"], "applicationCategory": "BusinessApplication",
           "applicationSubCategory": L(p["cat"], lang), "operatingSystem": "Web", "description": L(p["desc"], lang), "url": {"tower": TOWER, "growth": GROWTH}.get(key, BASE + slug),
           "publisher": {"@id": BASE + "#organization", "@type": "Organization", "name": "ZirconAI Technology"}, "inLanguage": "fr-FR" if fr else "en",
           "featureList": [L(x, lang) for _, items in p["groups"] for x in items]}
    if key == "tower":
        app["offers"] = {"@type": "Offer", "price": "0", "priceCurrency": "EUR", "url": TOWER, "description": L(("Essai gratuit", "Free trial"), lang)}
    if p["status"] != "available":
        app["releaseNotes"] = L(p["release"], lang) if p.get("release") else L(("Bientôt disponible — aucune date annoncée.", "Coming soon — no date announced."), lang)
        if p.get("release_date"):
            app["datePublished"] = p["release_date"]
    titles = {"tower": (("Smart Tower Project — Gestion de projet intelligente & orchestration humain-IA | ZirconAI", "Smart Tower | AI-Powered Project Management & Intelligent Automation"),
                        ("Smart Tower Project, la plateforme SaaS de gestion de projet propulsée par l'IA : planification, cycle de vie, agents IA, orchestration multi-agent, tests et QA, suivi du temps, reporting et intégrations API.",
                         "Manage your entire project lifecycle with Smart Tower, an intelligent AI-powered project management platform combining AI agents, human collaboration, automated workflows, test management, time tracking and intelligent integrations.")),
              "docyra": (("DOCYRA AI — Gestion documentaire intelligente (ECM IA) | ZirconAI", "DOCYRA AI — The Next Generation of Intelligent Document Management | ZirconAI"),
                         ("DOCYRA AI, la future plateforme ECM propulsée par l'IA : OCR, classification, recherche sémantique, RAG, workflows et intégrations Microsoft 365. Bientôt disponible — rejoignez la liste d'attente.",
                          "DOCYRA AI, the upcoming AI-powered ECM platform: OCR, classification, semantic search, RAG, workflows and Microsoft 365 integrations. Coming soon — join the waiting list.")),
              "growth": (("GrowthAI — SaaS SEO, GEO et prospection propulsé par l'IA | ZirconAI", "GrowthAI — AI-Powered SEO, GEO & Prospecting SaaS | ZirconAI"),
                         ("GrowthAI, le SaaS de ZirconAI pour gérer votre SEO, votre GEO (visibilité dans ChatGPT, Perplexity, Gemini) et vos campagnes de prospection.",
                          "GrowthAI, ZirconAI's SaaS to manage your SEO, your GEO (visibility in ChatGPT, Perplexity, Gemini) and your prospecting campaigns.")),
              "migration": (("ZirconAI Migration — SaaS de migration de données et documents", "ZirconAI Migration — Data & Document Migration SaaS"),
                            ("ZirconAI Migration lance et suit en temps réel vos migrations de données et documents, de tout système vers un SaaS ou le cloud. Disponible le 3 janvier 2027.",
                             "ZirconAI Migration launches and tracks your data and document migrations in real time, from any system to SaaS or cloud. Available 3 January 2027.")),
              "control": (("Intelligence SaaS Control Tower — piloter les IA de développement", "Intelligence SaaS Control Tower — Steer Your Development AIs"),
                          ("Contrôlez les IA qui développent sur vos SaaS existants : analyse par Victor, assistant AMOA, équipe mobilisée, suivi IA. Bêta, publication le 3 janvier 2027.",
                           "Control the AIs developing on your existing SaaS: analysis by Victor, AMOA assistant, team engagement, AI tracking. Beta, launching 3 January 2027.")),
              "academy": (("ZirconAI Academy — Formation IA et développement des compétences | ZirconAI", "ZirconAI Academy — Learn AI. Build Skills. Transform Your Future."),
                          ("ZirconAI Academy, la future plateforme de formation professionnelle à l'IA : IA générative, LLM, agents, RAG, prompt engineering, architecture IA. Bientôt disponible.",
                           "ZirconAI Academy, the upcoming professional AI learning platform: generative AI, LLMs, agents, RAG, prompt engineering, AI architecture. Coming soon."))}[key]
    bc = [(c[0], c[1] or slug) for c in crumbs]
    return page(slug, lang, L(titles[0], lang), L(titles[1], lang), body, bc, [app, faq_ld(qa)], alt=alt, active="produits")


for k in ("tower", "growth", "migration", "control", "docyra", "academy"):
    built.append(product_page(k, "fr")); built.append(product_page(k, "en"))


# ---------------- AI TEAM
def team_page(lang):
    fr = lang == "fr"
    body = hero(L(("Équipe IA", "AI Team"), lang), L(("Agents IA : rencontrez l'équipe d'intelligences spécialisées de ZirconAI", "AI Agents: Meet the ZirconAI Intelligent Workforce"), lang),
                L(("ZirconAI a développé ses propres agents IA spécialisés, configurés avec des instructions, des rôles, des Skills, des outils et des mécanismes d'orchestration dédiés. Ensemble, ils forment une main-d'œuvre numérique connectée, sous contrôle humain.",
                   "ZirconAI has developed its own specialised AI agents, configured with dedicated instructions, roles, Skills, tools and orchestration mechanisms. Together they form a connected digital workforce under human control."), lang),
                [(L(("Parler à Victor", "Talk to Victor"), lang), "#victor", "victor"), (L(("Voir l'intelligence connectée", "See connected intelligence"), lang), "#connected")],
                crumbs=[(L(("Accueil", "Home"), lang), "index.html" if fr else "en.html"), (L(("Équipe IA", "AI Team"), lang), None)], lang=lang)
    legend = L(("Statuts : <b>Disponible</b> — conversation ouverte sur le site ; <b>Occupé</b> ; <b>Hors ligne</b> ; <b>Bientôt disponible</b> — l'agent existe mais sa conversation sur le site n'est pas encore connectée à un service d'inférence. Seul Victor répond aujourd'hui, en mode accueil (réponses issues de la base de connaissances ZirconAI).",
                "Statuses: <b>Available</b> — chat open on the site; <b>Busy</b>; <b>Offline</b>; <b>Coming soon</b> — the agent exists but its site chat is not yet connected to an inference service. Only Victor answers today, in concierge mode (answers from the ZirconAI knowledge base)."), lang)
    body += section(L(("Nos agents", "Our agents"), lang), L(("14 intelligences spécialisées", "14 specialised intelligences"), lang),
                    agents_grid(lang) + f'<p class="zc-note">{legend}</p>',
                    intro=L(("Cliquez sur un portrait pour découvrir le rôle, les Skills, les outils autorisés et les collaborations de chaque agent.", "Click a portrait to see each agent's role, Skills, authorised tools and collaborations."), lang))
    body += section(L(("Intelligence connectée", "Connected intelligence"), lang), L(("Victor au centre, les agents spécialisés autour", "Victor at the centre, specialised agents around him"), lang),
                    network(lang), sid="connected", alt=True,
                    intro=L(("Comment une demande circule dans l'écosystème : routage contrôlé et auditable, échanges limités aux informations autorisées, validation humaine pour les actions sensibles.",
                             "How a request flows through the ecosystem: controlled and auditable routing, exchanges limited to authorised information, human approval for sensitive actions."), lang))
    body += section(L(("Gouvernance", "Governance"), lang), L(("Des agents puissants, encadrés", "Powerful agents, governed"), lang),
                    grid([card(L(("Permissions et outils", "Permissions and tools"), lang), L(("Chaque agent n'accède qu'aux outils explicitement autorisés pour son rôle.", "Each agent only uses the tools explicitly authorised for its role."), lang)),
                          card(L(("Validation humaine", "Human approval"), lang), L(("Saphir n'exécute aucune action de sécurité intrusive sans autorisation explicite ; les agents de développement ne déploient rien en production sans approbation.", "Saphir never runs intrusive security actions without explicit authorisation; development agents never deploy to production without approval."), lang)),
                          card(L(("Traçabilité et coûts", "Audit and costs"), lang), L(("Journaux d'audit, comptage des tokens et seuils de coût par agent, avec AI Cost Intelligence.", "Audit logs, token metering and cost thresholds per agent, with AI Cost Intelligence."), lang))]))
    body += cta_band(lang)
    slug, alt = ("ai-team.html", "en-ai-team.html") if fr else ("en-ai-team.html", "ai-team.html")
    title = L(("Équipe IA ZirconAI — 14 agents IA spécialisés orchestrés par Victor", "ZirconAI AI Team — 14 Specialised AI Agents Orchestrated by Victor"), lang)
    desc = L(("Rencontrez les agents IA propriétaires de ZirconAI : Victor (orchestrateur), Nathalie, Noémie, Rodolphe, Saphir, Nathan, Romain, Raphaël, Samantha et d'autres, avec leurs rôles, Skills et collaborations.",
              "Meet ZirconAI's proprietary AI agents: Victor (orchestrator), Nathalie, Noémie, Rodolphe, Saphir, Nathan, Romain, Raphaël, Samantha and more, with their roles, Skills and collaborations."), lang)
    il = {"@context": "https://schema.org", "@type": "ItemList", "name": title, "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": f'{a["name"]} — {L(a["role"], lang)}'} for i, a in enumerate(AGENTS)]}
    return page(slug, lang, title, desc, body, [(c, u) for c, u in [(L(("Accueil", "Home"), lang), "index.html" if fr else "en.html"), (L(("Équipe IA", "AI Team"), lang), slug)]], [il], alt=alt, active="team")


built.append(team_page("fr")); built.append(team_page("en"))

# ---------------- AI SKILLS (FR)
skills_cards = []
for name, cat, status, catlabel, desc, uses, compat in SKILLS:
    stc = {"integrated": "st-integrated", "available": "st-available", "demo": "st-demo"}[status]
    skills_cards.append(f'<div class="zc-card zc-skill" data-cat="{cat}"><span class="zc-badge {stc}">{e(SKILL_STATUS[status][0])}</span><span class="zc-kicker">{e(catlabel)}</span><h3>{e(name)}</h3><p>{e(desc)}</p>'
                        f'<dl><dt>Cas d\'usage</dt><dd>{e(", ".join(uses))}</dd><dt>Compatibilité</dt><dd>{e(compat)}</dd></dl></div>')
for sid, name, purpose, caps in COST_SKILLS:
    skills_cards.append(f'<div class="zc-card zc-skill" data-cat="cost"><span class="zc-badge st-available">Disponible</span><span class="zc-kicker">Coûts IA</span><h3>{e(name)}</h3><p>{e(purpose[0])}.</p>'
                        f'<dl><dt>Cas d\'usage</dt><dd>{e(", ".join(caps[0][:3]))}</dd><dt>Compatibilité</dt><dd>Architectures multi-fournisseurs, modèles locaux</dd></dl><a class="zc-more" href="ai-cost-intelligence.html#{sid}">Détails →</a></div>')
filt = '<div class="zc-filter" data-target="#zc-skills" role="group" aria-label="Filtrer les Skills">' + "".join(
    f'<button type="button" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{e(v)}</button>' for k, v in SKILL_CATS) + "</div>"
services = ["Conception de Skills IA sur mesure", "Intégration multi-modèles des Skills", "Architecture des Skills", "Optimisation des Skills", "Évaluation des Skills", "Versionnage des Skills", "Sécurité des Skills", "Gestion du cycle de vie des Skills", "Maintenance des Skills", "Bibliothèques de Skills d'entreprise"]
body = hero("AI Skills", "Donnez aux modèles d'IA les compétences pour travailler mieux",
            "ZirconAI conçoit, développe, intègre, maintient et optimise des AI Skills propriétaires pour différents modèles et environnements d'IA. Une Skill est une capacité spécialisée : méthodes structurées, instructions, connaissances, workflows et outils pour une tâche professionnelle précise.",
            [("Explorer la galerie", "#galerie"), ("AI Cost Intelligence", "ai-cost-intelligence.html")], crumbs=[("Accueil", "index.html"), ("AI Skills", None)])
body += section("Services", "ZirconAI AI Skills Engineering", '<ul class="zc-feats">' + "".join(f"<li>{e(s)}</li>" for s in services) + "</ul>")
body += section("Galerie", "Galerie officielle des Skills", filt + f'<div class="zc-grid cols-3" id="zc-skills">{"".join(skills_cards)}</div>' +
                '<p class="zc-note">Statuts : <b>Intégrée</b> — utilisée dans un produit ZirconAI ; <b>Disponible</b> — prête à être déployée chez un client ; <b>Démonstration</b> — présentée à titre illustratif, liée à un produit en préparation.</p>', sid="galerie", alt=True)
body += skills_matrix_section(globals())
body += cta_band("fr", "Construisons les Skills de vos modèles", "Parlez-nous de vos tâches métier : nous concevons les Skills, les intégrons à vos modèles et les maintenons dans le temps.")
built.append(page("ai-skills.html", "fr", "AI Skills Engineering — Skills IA propriétaires pour modèles multi-fournisseurs | ZirconAI",
                  "ZirconAI conçoit, intègre, évalue, versionne et maintient des AI Skills propriétaires : gestion de projet, documents, OCR, architecture, orchestration multi-modèles, SQL, DevOps, tests, automatisation, RAG et maîtrise des coûts IA.",
                  body, [("Accueil", "index.html"), ("AI Skills", "ai-skills.html")], [], active="skills"))


# ---------------- AI COST INTELLIGENCE (FR + EN)
def cost_page(lang):
    fr = lang == "fr"
    body = hero(L(("Gestion intelligente des coûts IA", "Intelligent AI Cost Management"), lang), L(("Maîtrisez vos coûts IA. Optimisez chaque token.", "Control Your AI Costs. Maximize Every Token."), lang),
                L(("ZirconAI développe des Skills et des capacités d'orchestration qui aident les entreprises à suivre, contrôler et optimiser leur consommation d'intelligence artificielle sur plusieurs modèles et fournisseurs. Objectif : un usage de l'IA plus prévisible, plus efficace et économiquement durable.",
                   "ZirconAI develops intelligent Skills and orchestration capabilities that help businesses monitor, control and optimize their artificial intelligence consumption across multiple models and providers — making enterprise AI usage more predictable, efficient and economically sustainable."), lang),
                [(L(("Optimiser vos coûts IA", "Optimize Your AI Costs"), lang), ("contact.html?interet=AI%20Cost%20Optimization" if fr else "en-contact.html?interest=AI%20Cost%20Optimization")),
                 (L(("Explorer AI Cost Intelligence", "Explore AI Cost Intelligence"), lang), "#dashboard"),
                 (L(("Discuter de votre stratégie budgétaire IA", "Discuss Your AI Budget Strategy"), lang), ("contact.html?interet=Token%20Optimization" if fr else "en-contact.html?interest=Token%20Optimization"))],
                crumbs=[(L(("Accueil", "Home"), lang), "index.html" if fr else "en.html"), ("AI Cost Intelligence", None)], lang=lang,
                slogan=L(("Chaque token compte. Chaque décision compte.", "Every Token Matters. Every Decision Counts."), lang))
    body += section("Skills", L(("Six Skills pour maîtriser les coûts de l'IA", "Six Skills to control AI costs"), lang), cost_skills(lang))
    body += section("Dashboard", "AI Cost Intelligence Dashboard", dashboard(lang), sid="dashboard", alt=True,
                    intro=L(("Illustration du tableau de bord : dépenses totales, budget, tokens, coûts par fournisseur, modèle, agent et projet, prévisions, alertes et opportunités. Les chiffres réels ne s'affichent qu'une fois connecté à vos données d'usage.",
                             "Dashboard illustration: total spend, budget, tokens, cost per provider, model, agent and project, forecasts, alerts and opportunities. Real figures are only shown once connected to your actual usage data."), lang))
    body += section(L(("Pourquoi", "Why it matters"), lang), L(("Opérer l'IA sans perdre le contrôle", "Run AI without losing control"), lang),
                    f'<p class="zc-intro">{e(L(("ZirconAI aide les organisations à opérer des écosystèmes IA intelligents tout en gardant la maîtrise des budgets, de la consommation de tokens, du choix des modèles et des coûts opérationnels.", "ZirconAI helps organizations operate intelligent AI ecosystems while maintaining control over budgets, token consumption, model selection and operational costs."), lang))}</p>')
    qa = [(L(("Comment réduire la consommation de tokens ?", "How can token consumption be reduced?"), lang), L(("En optimisant la structure des prompts, en supprimant le contexte redondant, en résumant l'historique, en limitant la longueur des réponses et en routant les tâches simples vers des modèles plus petits. Le Token Optimizer Skill mesure la consommation avant et après.", "By optimising prompt structure, removing redundant context, summarising history, limiting response length and routing simple tasks to smaller models. The Token Optimizer Skill measures consumption before and after."), lang)),
          (L(("Qu'est-ce que le routage intelligent des modèles ?", "What is intelligent model routing?"), lang), L(("C'est le choix automatique du modèle le plus adapté à chaque tâche selon sa complexité, son coût, sa performance et la sensibilité des données, avec des stratégies de repli entre fournisseurs.", "It is the automatic choice of the most suitable model for each task based on complexity, cost, performance and data sensitivity, with fallback strategies across providers."), lang)),
          (L(("Les chiffres du tableau de bord sont-ils réels ?", "Are the dashboard figures real?"), lang), L(("Non. Ils sont synthétiques et servent de démonstration. Connecté à vos données d'usage, le tableau de bord affiche vos chiffres réels.", "No. They are synthetic demonstration data. Once connected to your usage data, the dashboard shows your real figures."), lang))]
    body += faq(qa, lang) + cta_band(lang)
    slug, alt = ("ai-cost-intelligence.html", "en-ai-cost-intelligence.html") if fr else ("en-ai-cost-intelligence.html", "ai-cost-intelligence.html")
    svc = {"@context": "https://schema.org", "@type": "Service", "name": "AI Cost Intelligence & Token Optimization", "provider": {"@id": BASE + "#organization", "@type": "Organization", "name": "ZirconAI Technology"},
           "serviceType": ["AI budget management", "Token optimization", "Intelligent model routing", "AI cost forecasting", "Context management", "AI provider performance analysis"], "url": BASE + slug, "areaServed": ["France", "Europe", "Tunisie"]}
    return page(slug, lang, L(("AI Cost Intelligence — Optimisation des coûts IA et des tokens | ZirconAI", "AI Cost Intelligence — AI Cost Optimization & Token Optimization | ZirconAI"), lang),
                L(("Maîtrisez vos coûts IA : gestion des budgets IA, optimisation des tokens, routage intelligent des modèles, prévision des dépenses, gestion du contexte et analyse des fournisseurs, avec les Skills ZirconAI.",
                   "Control your AI costs: AI budget management, token optimization, intelligent model routing, cost forecasting, context management and provider analysis with ZirconAI Skills."), lang),
                body, [(L(("Accueil", "Home"), lang), "index.html" if fr else "en.html"), ("AI Cost Intelligence", slug)], [svc, faq_ld(qa)], alt=alt, active="skills")


built.append(cost_page("fr")); built.append(cost_page("en"))

# ---------------- TRANSFORMATION IA
body = hero("Transformation IA", "Faites de votre organisation une entreprise propulsée par l'IA",
            "ZirconAI accompagne les entreprises vers des organisations connectées où l'expertise humaine, les applications métier et l'intelligence artificielle travaillent ensemble.",
            [("Démarrer votre transformation IA", "contact.html?interet=AI%20Transformation"), ("Migration intelligente", "migration-intelligente.html")], crumbs=[("Accueil", "index.html"), ("Transformation IA", None)])
for i, (sid, t, items) in enumerate(TRANSFO):
    extra = ""
    if sid in CAP_DELIVERIES:
        extra = ('<h3 class="zc-h3" id="' + sid + '-realisations" style="margin:34px 0 14px">Réalisations</h3>' + grid([card(x["title"], x["what"], badge=("st-integrated", "Livré"), kicker=x["period"],
                 extra=f'<p class="zc-note" style="margin-top:12px">{e(x["client"])}. ' + (f'Taux de réussite : {e(x["success_rate"])} ({e(x["success_basis"])}).' if x["success_rate"] else "Taux de réussite : mesure en cours de documentation.") + "</p>")
                 for x in CAP_DELIVERIES[sid]], "cols-3"))
    body += section(f"0{i + 1}", t[0], '<ul class="zc-feats">' + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>" + extra, sid=sid, alt=i % 2 == 1)
body += cta_band("fr")
svc = {"@context": "https://schema.org", "@type": "Service", "name": "Transformation IA des entreprises", "provider": {"@id": BASE + "#organization", "@type": "Organization", "name": "ZirconAI Technology"},
       "serviceType": [t[0] for _, t, _ in TRANSFO], "areaServed": ["France", "Europe", "Tunisie"], "url": BASE + "transformation-ia.html"}
built.append(page("transformation-ia.html", "fr", "Transformation IA des entreprises — stratégie, architecture, IA locale et hybride | ZirconAI",
                  "Stratégie IA, architecture IA d'entreprise et multi-agent, IA locale et privée, cloud et IA hybride, automatisation intelligente et RAG d'entreprise : ZirconAI transforme votre organisation en entreprise propulsée par l'IA.",
                  body, [("Accueil", "index.html"), ("Transformation IA", "transformation-ia.html")], [svc], active="transfo"))

# ---------------- MIGRATION
body = hero("Migration intelligente", "De l'IT traditionnelle à l'organisation intelligente. De bout en bout.",
            "ZirconAI accompagne les organisations tout au long de leurs projets de migration et de modernisation, jusqu'à une organisation intelligente, connectée et propulsée par l'IA.",
            [("Planifier votre migration", "contact.html?interet=Intelligent%20Migration"), ("Découvrir ZirconAI Migration", "zirconai-migration.html")], crumbs=[("Accueil", "index.html"), ("Transformation IA", "transformation-ia.html"), ("Migration intelligente", None)])
body += section("Outil", "ZirconAI Migration : suivez vos migrations en temps réel",
                '<p class="zc-intro">Notre SaaS ZirconAI Migration lance et suit vos migrations de données et de documents, de n\'importe quel système vers un SaaS ou un composant cloud, grâce aux API. Disponible le 3 janvier 2027.</p>' +
                btns([("Découvrir ZirconAI Migration", "zirconai-migration.html"), ("Être informé du lancement", "contact.html?interet=ZirconAI%20Migration")]), alt=True)
body += section("Parcours", "Six étapes, une seule équipe", grid([card(t, items=items, kicker=f"Étape {i + 1}") for i, (t, items) in enumerate(MIGRATION)], "cols-3"),
                intro="Chaque étape est validée avant la suivante, avec une stratégie de retour arrière et une attention constante à la continuité d'activité.")
body += cta_band("fr", "Prêt à moderniser votre système d'information ?")
svc = {"@context": "https://schema.org", "@type": "Service", "name": "Migration intelligente de bout en bout", "provider": {"@id": BASE + "#organization", "@type": "Organization", "name": "ZirconAI Technology"},
       "serviceType": [t for t, _ in MIGRATION], "url": BASE + "migration-intelligente.html"}
built.append(page("migration-intelligente.html", "fr", "Migration intelligente — de l'IT traditionnelle à l'organisation IA | ZirconAI",
                  "Migration IT intelligente de bout en bout : découverte, stratégie, migration des données et applications, intégration de l'IA, tests et validation, mise en production et exploitation.",
                  body, [("Accueil", "index.html"), ("Transformation IA", "transformation-ia.html"), ("Migration intelligente", "migration-intelligente.html")], [svc], active="transfo"))

# ---------------- TECHNOLOGIES
tech_html = "".join(f'<h3 style="margin:26px 0 12px;font-size:20px">{e(cat)}</h3><div class="zc-tech">' + "".join(f"<span>{e(t)} <i>Intégrable</i></span>" for t in items) + "</div>" for cat, items in TECH)
body = hero("Technologie", "Écosystème technologique IA : connecter les technologies mondiales pour construire des organisations intelligentes",
            "ZirconAI travaille avec les principaux écosystèmes d'IA, de cloud, d'applications d'entreprise, d'automatisation et de données, et les intègre dans des architectures cohérentes.",
            [("Voir les démonstrations", "#demos"), ("Success stories", "etudes-de-cas.html")], crumbs=[("Accueil", "index.html"), ("Technologie", None)])
body += section("Écosystème", "Fournisseurs technologiques", tech_html +
                '<p class="zc-note">Les noms et marques cités appartiennent à leurs propriétaires. Leur mention n\'implique aucun partenariat officiel, certification ou statut de revendeur. Statuts : <b>Utilisé</b> — en production dans nos produits ; <b>Testé</b> — validé en environnement de test ; <b>Intégrable</b> — compatible, disponible pour une intégration.</p>', sid="fournisseurs")
body += section("Démonstrations", "Démonstrations d'architecture",
                grid([card(t, d, extra='<div class="zc-flow">' + '<em>→</em>'.join(f"<span>{e(c)}</span>" for c in comps) + "</div>", badge=("st-demo", "Architecture illustrative — concept ZirconAI")) for t, comps, d in DEMOS], "cols-3"),
                sid="demos", alt=True, intro="Six architectures types que ZirconAI peut concevoir. Ce sont des concepts illustratifs, pas des références clients.")
body += cta_band("fr")
built.append(page("technologies.html", "fr", "Écosystème technologique IA & démonstrations d'architecture | ZirconAI",
                  "Modèles d'IA, cloud, applications d'entreprise, automatisation et données : l'écosystème technologique que ZirconAI intègre, et six démonstrations d'architecture (RAG Microsoft 365, documents, gestion de projet, IA hybride, ITSM, migration).",
                  body, [("Accueil", "index.html"), ("Technologie", "technologies.html")], [], active="tech"))

# ---------------- CASE STUDIES
cases_html = []
arts = []
for c in CASES:
    cid = c["company"].lower().replace(" ", "-")
    facts = "".join(f"<li>{e(f)}</li>" for f in c["facts"])
    srcs = " · ".join(f'<a href="{u}" rel="noopener" target="_blank">{e(t)}</a> ({e(d)})' for t, u, d in c["sources"])
    cases_html.append(f'''<article class="zc-card zc-case" id="{cid}"><span class="zc-badge st-compatible">Étude de cas technologique mondiale — analyse indépendante</span>
<span class="zc-kicker" style="margin-top:34px">{e(c["theme"])}</span><h3 style="font-size:28px">{e(c["company"])}</h3><p>{e(c["providers"])}</p>
<h4>Ce qui a été publiquement rapporté</h4><ul>{facts}</ul>
<h4>Le schéma d'architecture</h4><p>{e(c["pattern"])}</p>
<h4>Interprétation ZirconAI</h4><p>{e(c["zircon"])}</p>
<p class="zc-src"><b>Sources :</b> {srcs}</p></article>''')
    arts.append({"@context": "https://schema.org", "@type": "Article", "headline": f'{c["company"]} — {c["theme"]} (analyse indépendante)', "author": {"@id": BASE + "#organization", "@type": "Organization", "name": "ZirconAI Technology"},
                 "about": c["company"], "inLanguage": "fr-FR", "url": BASE + "etudes-de-cas.html#" + cid, "citation": [u for _, u, _ in c["sources"]], "datePublished": "2026-11-28"})
body = hero("Success stories mondiales", "Success stories IA mondiales & études de cas d'entreprises",
            "Trois exemples publics montrent comment de grandes organisations adoptent l'intelligence artificielle. Ces entreprises ne sont pas clientes de ZirconAI : nous analysons des informations publiques et distinguons les faits rapportés de notre interprétation architecturale.",
            [("Démarrer votre transformation IA", "contact.html?interet=AI%20Transformation")], crumbs=[("Accueil", "index.html"), ("Success stories", None)])
body += section("Études de cas", "Trois organisations, trois schémas d'adoption", '<div class="zc-grid" style="grid-template-columns:1fr">' + "".join(cases_html) + "</div>")
body += section("Témoignages clients ZirconAI", "Votre histoire de transformation pourrait être la prochaine",
                '<p class="zc-intro">Cette section accueillera uniquement des témoignages réels de clients ZirconAI, publiés avec leur autorisation.</p>' + btns([("Démarrer votre transformation IA", "contact.html?interet=AI%20Transformation"), ("Témoignages", "/temoignages"), ("Études de cas ZirconAI", "/case-studies")]), alt=True)
built.append(page("etudes-de-cas.html", "fr", "Success stories IA mondiales : Morgan Stanley, Moderna, Siemens — analyses indépendantes | ZirconAI",
                  "Analyses indépendantes de trois adoptions de l'IA documentées publiquement : Morgan Stanley (assistants de connaissance avec OpenAI), Moderna (ChatGPT Enterprise) et Siemens (Industrial Copilot avec Microsoft). Sources et dates citées.",
                  body, [("Accueil", "index.html"), ("Success stories", "etudes-de-cas.html")], arts, active="tech", og_type="article"))


# ---------------- CONTACT (FR + EN)
def contact_page(lang):
    fr = lang == "fr"
    opts = "".join(f'<option value="{e(v)}">{e(v)}</option>' for v in INTERESTS)
    lab = (lambda a, b: a if fr else b)
    form = f'''<form class="zc-form" id="zc-contact" novalidate>
<label>{lab("Nom complet", "Full name")} <span class="req">*</span><input name="name" required maxlength="120" autocomplete="name"></label>
<label>{lab("Entreprise", "Company name")} <span class="req">*</span><input name="company" required maxlength="160" autocomplete="organization"></label>
<label>{lab("E-mail professionnel", "Professional email")} <span class="req">*</span><input name="email" type="email" required maxlength="254" autocomplete="email"></label>
<label>{lab("Téléphone", "Phone")}<input name="phone" type="tel" maxlength="40" autocomplete="tel"></label>
<label>{lab("Pays", "Country")} <span class="req">*</span><input name="country" required maxlength="80" autocomplete="country-name"></label>
<label>{lab("Sujet", "Subject")} <span class="req">*</span><input name="subject" required maxlength="160"></label>
<label class="full">{lab("Domaine d'intérêt", "Area of interest")} <span class="req">*</span><select name="interest" required><option value="">{lab("Choisir…", "Choose…")}</option>{opts}</select></label>
<label class="full">Message <span class="req">*</span><textarea name="message" rows="7" required minlength="20" maxlength="5000"></textarea></label>
<div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
<div class="full cf-turnstile" data-sitekey="" data-theme="dark"></div>
<label class="chk full"><input type="checkbox" name="consent" required> <span>{lab("J'accepte que ZirconAI utilise ces informations pour répondre à ma demande. Elles ne sont ni revendues ni utilisées à d'autres fins, et je peux demander leur suppression à tout moment en écrivant à " + MAIL + ".", "I agree that ZirconAI may use this information to answer my request. It is never sold or used for other purposes, and I can ask for its deletion at any time by writing to " + MAIL + ".")} <span class="req">*</span></span></label>
<button type="submit">{lab("Envoyer ma demande", "Send my request")}</button>
<div class="zc-form-msg" role="status" aria-live="polite"></div>
</form>'''
    body = hero("Contact", lab("Parlons de votre projet IA", "Let's talk about your AI project"),
                lab(f"Produit, transformation IA, AI Skills ou optimisation des coûts : décrivez votre besoin, nous vous répondons rapidement. Vous pouvez aussi écrire à {MAIL}.",
                    f"Product, AI transformation, AI Skills or cost optimisation: describe your need and we will get back to you quickly. You can also email {MAIL}."),
                [(lab("Parler à Victor", "Talk to Victor"), "ai-team.html#victor" if fr else "en-ai-team.html#victor", "victor")],
                crumbs=[(lab("Accueil", "Home"), "index.html" if fr else "en.html"), ("Contact", None)], lang=lang)
    body += f'<section><div class="wrap" style="max-width:900px">{form}<p class="zc-note">{lab("Les champs marqués * sont obligatoires. Vos données sont transmises de façon sécurisée et traitées conformément au RGPD.", "Fields marked * are required. Your data is transmitted securely and processed in accordance with the GDPR.")}</p></div></section>'
    slug, alt = ("contact.html", "en-contact.html") if fr else ("en-contact.html", "contact.html")
    cp = {"@context": "https://schema.org", "@type": "ContactPage", "name": "Contact ZirconAI", "url": BASE + slug, "about": {"@id": BASE + "#organization"}}
    return page(slug, lang, lab("Contact — ZirconAI | Produits SaaS intelligents & transformation IA", "Contact — ZirconAI | Intelligent SaaS & Enterprise AI Transformation"),
                lab(f"Contactez ZirconAI pour Smart Tower, DOCYRA AI, ZirconAI Academy, la transformation IA, les AI Skills ou l'optimisation des coûts IA. E-mail : {MAIL}.",
                    f"Contact ZirconAI about Smart Tower, DOCYRA AI, ZirconAI Academy, AI transformation, AI Skills or AI cost optimization. Email: {MAIL}."),
                body, [(lab("Accueil", "Home"), "index.html" if fr else "en.html"), ("Contact", slug)], [cp], alt=alt, active="contact")


built.append(contact_page("fr")); built.append(contact_page("en"))

# ---------------- BLOG (re-skin)
POST = ("Vos données face à l'IA : mythe de la boîte noire ou réalité maîtrisable ?", BLOG_URL + "2026/08/vos-donnees-face-lia-mythe-de-la-boite.html", "2026-08-22", "22 août 2026",
        "Comment protéger les données sensibles utilisées avec l'IA : risques illustrés par des incidents réels, pseudonymisation, chiffrement, contrôle d'accès, engagements contractuels et rôle de la gouvernance.")
body = hero("Blog ZirconAI", "Analyses sur l'IA, les données et la cybersécurité",
            "Les architectes de ZirconAI partagent leurs analyses : protection des données, agents IA, AI Skills, coûts de l'IA et transformation des organisations.",
            [("Ouvrir le blog complet", BLOG_URL), ("Flux RSS", BLOG_URL + "feeds/posts/default?alt=rss")], crumbs=[("Accueil", "index.html"), ("Blog", None)])
body += section("Derniers articles", "Articles récents",
                f'<article class="zc-card" style="max-width:860px"><span class="zc-kicker"><time datetime="{POST[2]}">{POST[3]}</time> · IA &amp; protection des données</span><h3 style="font-size:24px"><a href="{POST[1]}" rel="noopener" target="_blank">{e(POST[0])}</a></h3><p>{e(POST[4])}</p>{btns([("Lire l’article", POST[1])])}</article>')
blog_ld = {"@context": "https://schema.org", "@type": "Blog", "name": "Blog ZirconAI", "url": BASE + "blog.html", "publisher": {"@id": BASE + "#organization", "@type": "Organization", "name": "ZirconAI Technology"},
           "blogPost": [{"@type": "BlogPosting", "headline": POST[0], "url": POST[1], "datePublished": POST[2], "description": POST[4], "author": {"@type": "Organization", "name": "ZirconAI Technology"}}]}
built.append(page("blog.html", "fr", "Blog ZirconAI — IA, agents, données et cybersécurité",
                  "Le blog de ZirconAI : analyses sur l'intelligence artificielle en entreprise, la protection des données face à l'IA, les agents IA, les AI Skills et la maîtrise des coûts de l'IA.",
                  body, [("Accueil", "index.html"), ("Blog", "blog.html")], [blog_ld]))

# ---------------- RÉALISATIONS (success stories, témoignages, ROI, études de cas)
built += build_success_pages(globals())
built.append(build_founder_page(globals()))

print("built", len(built), "pages:", " ".join(built))
json.dump({"nav_fr": header("fr", None, None), "footer_fr": footer("fr")}, open(pathlib.Path(__file__).parent / "v2_chrome.json", "w"), ensure_ascii=False)
