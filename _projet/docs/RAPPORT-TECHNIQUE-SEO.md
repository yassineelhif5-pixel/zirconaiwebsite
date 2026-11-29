# ZirconAI : rapport technique et SEO de la refonte « AI-Native SaaS Company »

Date : 28 novembre 2026. Site : français (principal), avec les pages clés en anglais reliées par hreflang.

## 1. Inventaire initial

- **Technologie** : site statique HTML/CSS/JS sans framework, avec un CSS propre à chaque page. Pas de backend : le formulaire passait par EmailJS, avec des clés dans la page.
- **Produits initiaux** : DocWise, InvoiceFlow, StockPilot, ShieldAI, ZirconAI Monitor et Smart Tower Project. Seul Smart Tower est conservé.
- **Agents et orchestration** : aucun service d'inférence connecté au site. Il y avait seulement un assistant à base de connaissances (ajouté précédemment) et la page de démonstration Ziricon, avec des réponses scriptées.
- **E-mail** : EmailJS vers ai@zirconai.fr, remplacé par une fonction serveur vers ContactAI@zirconai.fr.
- **Dossier `old/`** : ancien WordPress contenant des identifiants. Il est exclu du livrable.

## 2. Ce qui est livré (sections 1 à 18 du master prompt)

| # | Livrable | Statut | Où |
|---|---|---|---|
| 1 | Nouvelle page d'accueil | Fait | index.html, en.html |
| 2 | Catalogue officiel à 3 produits | Fait | produits.html ; anciens SaaS supprimés et redirigés en 301 |
| 3 | Smart Tower | Fait (disponible) | smart-tower.html, en-smart-tower.html |
| 4 | DOCYRA AI | Fait (« bientôt disponible », sans date) | docyra-ai.html, en-docyra-ai.html |
| 5 | ZirconAI Academy | Fait (« bientôt disponible ») | zirconai-academy.html, en-zirconai-academy.html |
| 6 | Page Équipe IA, 14 agents | Fait | ai-team.html, en-ai-team.html |
| 7 | Fiches interactives des agents | Fait | rôle, description, capacités, Skills, outils autorisés, collaborations, statut, chat |
| 8 | Conversations réelles | Partiel | Victor répond en mode accueil (base de connaissances). Les autres agents sont « Bientôt disponible », chat désactivé. Passerelle LLM prête : workers/agents |
| 9 | Visualisation de l'intelligence connectée | Fait | ai-team.html#connected, marquée « Démonstration illustrative » |
| 10 | Galerie de Skills (au moins 10) | Fait (16) | ai-skills.html#galerie, filtrable, statuts Intégrée / Disponible / Démonstration |
| 11–16 | Les 6 Skills de coût | Fait | ai-cost-intelligence.html |
| 17 | Tableau de bord AI Cost Intelligence | Fait | données synthétiques clairement signalées |
| 18 | Pages Transformation IA | Fait | transformation-ia.html (6 domaines, ancres) |
| 19 | Migration intelligente | Fait | migration-intelligente.html |
| 20 | Écosystème technologique | Fait | technologies.html (noms en texte, sans logos) |
| 21 | 3 études de cas sourcées | Fait | etudes-de-cas.html (Morgan Stanley, Moderna, Siemens) |
| 22 | 6 démonstrations d'architecture | Fait | technologies.html#demos, marquées « Architecture illustrative — concept ZirconAI » |
| 23 | Formulaire de contact | Fait | contact.html, en-contact.html, plus les fonctions Netlify et Cloudflare |
| 24–28 | Métadonnées, JSON-LD, robots, sitemap, llms.txt | Fait | voir section 3 |
| 29 | Responsive et accessibilité | Vérifié | voir section 5 |
| 30 | Rapport | Ce document | — |

**Backend de la plateforme d'agents (section 15)** : seules les fondations sont livrées, pas une plateforme déployée.
- `backend/schema.sql` (PostgreSQL/Supabase) couvre :
  - le registre des agents, des Skills, des fournisseurs et des modèles ;
  - les règles de routage, les sessions et les messages ;
  - le comptage des tokens et des coûts, et les politiques budgétaires ;
  - les permissions d'outils, les approbations humaines et le journal d'audit ;
  - l'isolation par client (RLS).
- `workers/agents/agents-worker.js` gère :
  - le registre et les prompts système des agents ;
  - la liste des agents autorisés ;
  - un filtre anti-injection de prompt ;
  - le comptage des tokens et un budget quotidien ;
  - un journal d'audit.

Le code source des produits (Smart Tower, etc.) n'était pas dans le zip, donc aucune orchestration existante n'a pu être réutilisée.

## 3. SEO et GEO

- **Titres et meta descriptions** : uniques sur chaque page. L'accueil EN reprend exactement le titre, la description et le H1 recommandés. L'accueil FR en est la traduction : « Construire la nouvelle génération de SaaS intelligents ».
- **Structure** : un seul H1 par page (vérifié automatiquement) et un fil d'Ariane visible.
- **JSON-LD (tout validé comme JSON)** :
  - Organization (avec slogan, zones servies, domaines d'expertise, contact) ;
  - WebSite ;
  - SoftwareApplication pour les 3 produits, en FR et en EN ;
  - Service pour la transformation, la migration et AI Cost Intelligence ;
  - Article pour les études de cas ;
  - ItemList pour les produits et les agents ;
  - ContactPage, Blog, BreadcrumbList ;
  - FAQPage uniquement lorsque la FAQ est visible sur la page.
- **Mots-clés prioritaires** : intégrés au contenu visible (AI SaaS Company, Intelligent SaaS Products, AI Agent Ecosystem, Multi-Agent Orchestration, AI Skills Engineering, AI Cost Optimization, Token Optimization, AI Budget Management, Intelligent Model Routing, Enterprise/Hybrid AI Architecture, Intelligent IT Migration, Local AI, Human-AI Collaboration…).
- **robots.txt** : trois groupes distincts.
  - Moteurs de recherche : autorisés.
  - Robots de recherche et de récupération des IA (OAI-SearchBot, ChatGPT-User, Claude-SearchBot, Claude-User, PerplexityBot…) : autorisés.
  - Robots d'entraînement (GPTBot, ClaudeBot, Google-Extended, CCBot…) : autorisés par défaut. Une ligne suffit pour les refuser.
  - `/api/` est exclu, et le fichier rappelle que robots.txt n'est pas une mesure de sécurité.
- **sitemap.xml** : 25 URL, avec les alternatives FR/EN déclarées.
- **llms.txt** : décrit le nouveau positionnement, les 3 produits et leur statut, les 14 agents, les Skills, et précise que les études de cas ne concernent pas des clients ZirconAI.
- **Redirections 301** : vers les nouvelles pages pour toutes les anciennes URL (`_redirects` et `.htaccess`).

## 4. Règles d'honnêteté appliquées

- Aucune date de lancement, aucun client, aucune certification, aucun partenariat ni chiffre de performance inventé.
- Les études de cas portent la mention « Étude de cas technologique mondiale — analyse indépendante ». Elles distinguent les faits rapportés (avec source et date) de l'interprétation ZirconAI, et ne contiennent aucune citation.
- La section témoignages affiche « Votre histoire de transformation pourrait être la prochaine » tant qu'il n'existe pas de témoignage réel.
- Les noms de technologies sont affichés en texte, sans logos, avec un avertissement sur l'absence de partenariat. Le statut par défaut est « Intégrable ».
- Le tableau de bord affiche des données synthétiques, signalées comme telles.

## 5. Tests effectués (navigateur Chrome headless)

- **Les 26 pages** : aucun lien interne cassé ni ancre manquante, un seul H1, JSON-LD valide, aucune erreur JavaScript, aucune image sans texte alternatif, aucune mention des anciens produits ni de l'ancienne adresse e-mail.
- **Interactions** :
  - menus déroulants et menu mobile ;
  - fiche de Saphir avec chat désactivé ;
  - bascule vers Victor, qui répond ;
  - animation du réseau ;
  - filtre des Skills ;
  - formulaire : validation, pré-sélection du domaine d'intérêt depuis l'URL, message de succès.
- **Fonction de contact** : 7 scénarios testés.
  - Cas acceptés (200) : envoi valide, honeypot.
  - Cas refusés : consentement absent (422), e-mail ou domaine d'intérêt invalide (422), mauvaise origine (403), 6e envoi depuis la même IP (429), clé manquante (500).
  - Le HTML du message est bien échappé.
- **Mobile (390 px)** : aucun débordement horizontal sur l'accueil, l'équipe IA, les coûts, le contact, À propos et l'accueil EN.

## 6. À vérifier ou compléter par ZirconAI

1. **Statut des Skills** : les mentions Intégrée, Disponible et Démonstration sont des propositions, à confirmer Skill par Skill.
2. **Statut des technologies** : passer en « Utilisé » ou « Testé » celles que vous utilisez réellement.
3. **Agents** : n'ouvrir la conversation d'un agent qu'une fois sa passerelle déployée.
4. **Pages à créer ensuite** (avec captures et démos réelles) : une page par famille de fonctionnalités Smart Tower, une page par service de transformation, et les versions EN de la transformation, de la migration, des Skills, de la technologie et des études de cas.
5. **Anciennes pages conservées** : `methode.html` et `security.html` gardent leur contenu d'origine, seuls le menu et le pied de page ont changé. `aboutme.html` (CV personnel) n'est relié à aucune page : à retirer du site public si vous voulez un positionnement 100 % éditeur.
6. **Smart Tower** : coller `docs/smart-tower-head-seo.html` dans l'application. Son titre actuel est « Control Tower · Configuration ».

## 7. Régénérer les pages

Les pages principales sont produites par `build/v2_build.py` à partir de `build/v2_data.py` (produits, Skills, études de cas…) et de `build/v2_agents.py` (agents). Après une modification, lancez `python3 build/v2_build.py public`.

## 6. Mise à jour SEO / GEO du 29 novembre 2026

Cette section complète le rapport du 28 novembre. Quand elles se contredisent, c'est elle qui fait foi.

### Inventaire à jour
- **Pages** : 38 fichiers HTML.
- **Plan du site** : 37 URL. Le CV (`aboutme.html`) en est volontairement absent, en attendant la décision du fondateur sur sa visibilité.
- **Catalogue** : 6 produits, dont 2 disponibles (Smart Tower et GrowthAI). Les autres sont en bêta ou à venir.
- **Nouvelles pages, avec URL propres** :
  - `/success-stories`
  - `/success-stories/14-companies`
  - `/temoignages`
  - `/ai-business-roi`
  - `/case-studies`
  - `notre-fondateur.html`
- **Nouvelles ancres** :
  - `ai-skills.html#matrice` (31 compétences IA) ;
  - `transformation-ia.html#mcp` (connecteurs MCP sur mesure).

### Titres et balises
- `seo_meta.py` couvre toutes les pages générées. Les titres font au plus 66 caractères et les descriptions entre 70 et 160 ; un contrôle automatique les vérifie.
- Les pages faites à la main (`apropos.html`, `methode.html`, `security.html`, `ziricon-assistant.html`) ont leurs propres balises, dont les longueurs ont été vérifiées.
- H1 réécrits pour porter les mots-clés :
  - « Agents IA » ;
  - « Écosystème technologique IA » ;
  - « Méthode de transformation IA » ;
  - « Cybersécurité de l'IA » ;
  - « entreprise d'intelligence artificielle basée à Paris ».
- Accueil : « ZirconAI | Expert IA à Paris : SaaS, agents IA & transformation ».

### Mots-clés travaillés

| Intention | Page cible |
|---|---|
| agents IA, orchestrateur IA, Victor | ai-team.html, notre-fondateur.html |
| connecteur MCP, Model Context Protocol, connecter Claude / ChatGPT / Copilot | transformation-ia.html#mcp, ai-skills.html#cap-mcp |
| ROI intelligence artificielle, simulateur ROI IA, rentabilité IA | /ai-business-roi |
| études de cas IA, réalisations IA, entreprises accompagnées | /success-stories, /case-studies, /success-stories/14-companies |
| témoignages transformation IA | /temoignages |
| AI Skills, compétences IA | ai-skills.html |
| expert IA Paris, entreprise IA Paris | index.html, apropos.html |

### Données structurées (JSON-LD)
- **Organization**, identique sur toutes les pages, y compris les pages faites à la main :
  - `sameAs` : blog, Smart Tower, GrowthAI, LinkedIn, Facebook, YouTube ;
  - `knowsAbout` : ajout des connecteurs MCP, de la mesure du ROI de l'IA et du GEO.
- **Nouveaux types** :
  - CollectionPage, WebPage et AboutPage ;
  - Service (accompagnement IA, mesure du ROI) ;
  - WebApplication (simulateur ROI gratuit) ;
  - FAQPage (réalisations, ROI, fondateur).
- **Volontairement absents** :
  - `Review` : aucun avis réel, et Google ignore les avis qu'une organisation publie sur elle-même ;
  - `Person` nommée : le fondateur ne souhaite pas que son nom figure sur la page fondateur.

### GEO (moteurs de réponse IA)
- **FAQ citables** :
  - `/success-stories` : entreprises accompagnées (5 noms autorisés), types de projets, mesure des résultats ;
  - `/ai-business-roi` : formules du ROI, types de gains, garanties, coûts à inclure ;
  - `notre-fondateur.html` : fondateur, créateur de Victor, certifications.
- **llms.txt** : ajout des réalisations, du ROI, de la matrice AI Skills, des connecteurs MCP, du fondateur, des réseaux sociaux et des pages Produits, Méthode, Cybersécurité et Accueil EN. Les règles de citation y sont indiquées : aucun chiffre client en dehors de ceux qui sont publiés.
- **robots.txt** : ajout de MistralAI-User (Le Chat), DuckAssistBot (DuckDuckGo AI) et Meta-ExternalFetcher (Meta AI).

### Modèle de reporting 3D
- Section `/ai-business-roi#reporting` (`assets/zc-report3d.js`, canvas sans dépendance) :
  - trois séries mensuelles : utilisateurs actifs, requêtes IA, heures gagnées ;
  - courbe de productivité ;
  - rotation à la souris ou au clavier, lecture chronologique, infobulles et indicateurs ;
  - import des données du visiteur, traitées dans son navigateur.
- Valeurs par défaut fictives, signalées par le badge « Données d'exemple » et par une note sous le graphique.

### Nom de la société : ZirconAI Technology
- Organization JSON-LD : `name` et `legalName` « ZirconAI Technology », `alternateName` « ZirconAI » et « ZirconAI Technologie ». WebSite : même nom, avec « ZirconAI » comme nom court.
- `og:site_name`, pied de page (« © 2026 ZIRCONAI TECHNOLOGY — PARIS, FRANCE »), mention légale, manifeste, `llms.txt`.
- Titres : accueil FR et EN, et page À propos. Les autres pages gardent le suffixe court « | ZirconAI », pour rester sous 66 caractères. Les moteurs relient les deux formes grâce à `alternateName`.
- Les noms de produits (ZirconAI Migration, ZirconAI Academy…) sont inchangés.

### Points ouverts
- **CV (`aboutme.html`)** : visibilité en attente de la décision du fondateur (avec nom, anonymisé ou masqué aux moteurs).
- **Mentions environnementales** : à n'ajouter qu'avec des faits vérifiables (directive (UE) 2024/825, applicable depuis le 27/09/2026).
- **Deux réalisations MCP** (plateforme d'audit ↔ Claude et ↔ ChatGPT, début 2026) : publiées sans nom de client. Taux de réussite à communiquer, avec ce qu'il mesure.
