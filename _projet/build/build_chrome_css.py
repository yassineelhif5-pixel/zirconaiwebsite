"""Génère assets/zc-chrome.css : le style de l'en-tête et du pied de page du site, cloisonné sous `.zc-chrome`.

Utilisé par les pages autonomes (ex. ziricon-assistant.html) qui ont leur propre feuille de style :
leurs règles génériques (header, footer, section, .btn, .wrap…) ne doivent pas se mélanger à celles du site.

Usage : python3 _projet/build/build_chrome_css.py .   (après v2_build.py)
Source : les styles intégrés d'une page générée + assets/zc-site.css.
"""
import re
import sys
from pathlib import Path

import tinycss2

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
P = ".zc-chrome"


def scope_selector(sel):
    sel = sel.strip()
    if not sel:
        return None
    if sel in (":root", "html", "body", "html body"):
        return P
    if re.match(r"^(html|body)\s*::", sel) or re.match(r"^body\.", sel) or sel.startswith("html."):
        return None                       # effets de page entière : pas dans un bloc cloisonné
    sel = re.sub(r"^(html\s+)?body\s+", "", sel)
    if sel == "*" or sel.startswith("*"):
        return f"{P}{sel[1:]}, {P} {sel}"
    return f"{P} {sel}"


def scope_rules(rules):
    out = []
    for r in rules:
        if r.type == "qualified-rule":
            prelude = tinycss2.serialize(r.prelude)
            sels = [s for s in (scope_selector(x) for x in prelude.split(",")) if s]
            if sels:
                out.append(", ".join(sels) + "{" + tinycss2.serialize(r.content) + "}")
        elif r.type == "at-rule":
            kw = r.lower_at_keyword
            if kw in ("media", "supports") and r.content is not None:
                inner = scope_rules(tinycss2.parse_rule_list(r.content, skip_comments=True, skip_whitespace=True))
                if inner:
                    out.append("@" + r.at_keyword + tinycss2.serialize(r.prelude) + "{" + "\n".join(inner) + "}")
            else:
                out.append(tinycss2.serialize([r]))      # @keyframes, @font-face… inchangés
    return out


def main():
    page = (ROOT / "technologies.html").read_text(encoding="utf-8")
    inline = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", page, re.S))
    site = (ROOT / "assets/zc-site.css").read_text(encoding="utf-8")
    css = inline + "\n" + site
    rules = tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True)
    out = scope_rules(rules)
    head = "/* Généré par _projet/build/build_chrome_css.py — ne pas modifier à la main. */\n"
    extra = f"""
/* Isolation vis-à-vis de la feuille de style de la page hôte */
{P}{{font-family:'Space Grotesk',system-ui,sans-serif;color:var(--stone);line-height:1.6;text-align:left}}
{P} footer{{border-top:0;position:relative}}
{P} a{{text-decoration:none}}
{P} img{{max-width:100%}}
"""
    (ROOT / "assets/zc-chrome.css").write_text(head + "\n".join(out) + extra, encoding="utf-8")
    print("zc-chrome.css :", len(out), "règles")


if __name__ == "__main__":
    main()
