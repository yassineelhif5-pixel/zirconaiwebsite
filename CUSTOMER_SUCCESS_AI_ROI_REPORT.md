# Rapport — Customer Success, AI Skills & ROI (zirconai.fr)

Date : 29 novembre 2026 · Périmètre : dépôt `yassineelhif5-pixel/zirconaiwebsite`, branche `main` au commit `30f97df`.

Ce fichier est interne : `.htaccess` bloque l'accès web aux fichiers `.md`.

---

## 1. Conclusion de l'analyse

| Élément demandé | Données réellement disponibles dans le dépôt |
|---|---|
| 14 sociétés accompagnées | **Aucune.** Pas de nom, de secteur, de contrat, de projet ni de livrable client. Le seul « 14 » du site désigne les **14 agents IA** (Victor, Nathalie…). |
| Témoignages clients | **Aucun.** L'accueil et `etudes-de-cas.html` indiquent explicitement qu'aucun témoignage n'est encore publié. |
| Études de cas clients | **Aucune.** Les trois études existantes (Morgan Stanley, Moderna, Siemens) sont des analyses de sources publiques, présentées comme des non-clients. |
| Données ROI | **Aucune donnée client.** Le tableau de bord AI Cost Intelligence utilise des données synthétiques, et le site le dit. |
| AI Skills | 16 Skills dans la galerie, avec des statuts publics : 1 intégrée, 13 disponibles, 2 en démonstration. Aucune n'est documentée comme livrée chez un client. |
| Produits | Smart Tower et GrowthAI sont disponibles. SaaS Control Tower est en bêta, ZirconAI Migration sort le 3 janvier 2027, Filewit AI et Academy sont « bientôt disponibles ». |
| Expérience du fondateur (`aboutme.html`) | Projets menés chez Partitio / Konica Minolta, Adservio et Laboratoires Medis en tant que salarié. Ce **ne sont pas des clients de ZirconAI** et ils ne sont pas présentés comme tels. |

**Décision :** le chiffre « 14 entreprises accompagnées » **n'est pas affiché** sur le site. La mission demande de le vérifier, et le dépôt ne permet pas de le justifier. Le titre l'affichera automatiquement dès que des fiches seront justifiées et validées (voir § 4).

## 1 bis. Mise à jour du 29/11/2026 — 5 entreprises communiquées

| Fiche | Société | Secteur | Nom publiable | Preuve | Contenu de la fiche |
|---|---|---|---|---|---|
| 01 | Novel Pharma | Pharmaceutique | Oui (confirmé par ZirconAI) | à fournir | à fournir |
| 02 | NEXTIS Comptabilité | Comptabilité / expertise comptable | Oui | à fournir | à fournir |
| 03 | NextPrompt | Informatique | Oui | à fournir | à fournir |
| 04 | RIVA TECH INNO | Technologie | Oui | à fournir | à fournir |
| 05 | Robost | à préciser | Oui | à fournir | à fournir |

Les 5 fiches sont publiées avec le nom et le secteur seulement. La page `/success-stories/14-companies` est désormais indexée et figure dans le sitemap. Le titre « N entreprises accompagnées » reste neutre tant qu'aucune preuve d'accompagnement n'est renseignée (`engagement_verified`). Les 9 autres entreprises restent à communiquer. Suivi : feuille de calcul privée « Entreprises accompagnées — informations à compléter ».

## 2. Ce qui a été réalisé

### Pages (FR)

| URL | Fichier | Contenu |
|---|---|---|
| `/success-stories` | `success-stories.html` | Hub avec indicateurs vérifiables (statiques, sans compteur animé), réalisations (état « en cours de documentation »), nature des réalisations (conseil / développement spécifique / SaaS), tableau produits × besoins × AI Skills, liens vers toute la rubrique. |
| `/success-stories/14-companies` | `success-stories-14-companies.html` | Fiches entreprises générées depuis le registre (filtres par secteur et par compétence IA dès qu'une fiche est publiée), méthode de documentation, règles d'anonymisation. Page en **noindex** tant qu'aucune fiche n'est publiée (contenu trop mince). |
| `/temoignages` | `temoignages.html` | Trois catégories (dirigeants, équipes techniques, utilisateurs métiers), charte de publication, processus de collecte en 6 étapes, formulaire de consentement, **3 questionnaires**. |
| `/ai-skills` → `ai-skills.html#matrice` | `ai-skills.html` | Nouvelle **matrice de 30 compétences** en 5 domaines. Pour chacune : description, problème résolu, fonctionnement, technologies, cas d'usage, maturité, statut, bénéficiaire, résultats et liens de preuve. Filtres par catégorie et par statut. |
| `/ai-business-roi` | `ai-business-roi.html` | Indicateurs, 3 formules, 4 niveaux de gains (constaté / estimé / potentiel / objectif), tableau ROI client (vide à ce jour), **simulateur interactif** avec graphique de trésorerie sur 36 mois, FAQ. |
| `/case-studies` | `case-studies.html` | Structure en 12 étapes, études clients (vide à ce jour), Smart Tower et GrowthAI présentés comme **réalisations internes** (et non comme cas clients), lien vers les analyses publiques. |

### Composants et intégration
- `assets/zc-success.css` / `assets/zc-success.js` : états vides, tableaux, cartes de témoignage, badges de type de gain, matrice filtrable, simulateur et graphique en SVG. Pas de dépendance externe, conforme à la CSP existante.
- Menu principal : nouvel onglet **Réalisations** (FR). « Success stories mondiales » y a été déplacé depuis le menu Technologie. Liens ajoutés dans le menu EN.
- Pied de page : nouvelle colonne **Réalisations**, et grille adaptative (`auto-fit`) au lieu de 5 colonnes fixes. Feuille `zc-site.css` passée en `v=5`.
- Navigation et pied de page mis à jour aussi dans les pages faites à la main (`apropos.html`, `methode.html`, `security.html`).
- Liens croisés depuis l'accueil et `etudes-de-cas.html` vers les témoignages et les études de cas.
- URL propres : réécritures dans `.htaccess` (OVH) et `_redirects` (Netlify / Cloudflare). Les formes `.html` redirigent en 301 vers l'URL propre, et `/ai-skills` redirige en 301 vers `/ai-skills.html`.
- `sitemap.xml` : 4 URL ajoutées. `/success-stories/14-companies` est exclue tant qu'elle est en noindex.
- `llms.txt` : nouvelle section qui indique aux moteurs IA de **ne citer aucun chiffre de clients** tant qu'il n'est pas publié.
- `seo_meta.py` : titres de 66 caractères maximum et descriptions de 160 caractères maximum pour les nouvelles pages.

### Données structurées (JSON-LD)
- Organization (existant), BreadcrumbList, CollectionPage, WebPage, Service (accompagnement IA, mesure du ROI), WebApplication (simulateur gratuit), FAQPage, et SoftwareApplication (mentions de Smart Tower et GrowthAI).
- `Article` est généré automatiquement pour chaque étude de cas publiée.
- **`Review` volontairement non utilisé** : il n'existe aucun avis réel, et Google ignore de toute façon les avis « self-serving » publiés par une organisation sur elle-même.
- **`Person`** n'est pas utilisé : aucune page de la rubrique n'a d'auteur nommé. Il sera à ajouter si un auteur réel signe des études de cas.

### Registre éditorial (« CMS »)
Le site est statique et n'a pas de CMS. La gestion se fait dans `_projet/build/success_data.py` :
- `COMPANIES` : 14 fiches **en brouillon**, avec tous les champs demandés, les autorisations distinctes (nom, logo, résultats, témoignage), la preuve d'accompagnement (interne, jamais publiée), le statut et les dates.
- `TESTIMONIALS`, `CASE_STUDIES`, `ROI_RECORDS` : modèles documentés, listes vides.
- `AI_CAPABILITIES` : les 31 compétences (dont « Connecteurs MCP sur mesure », ajoutée le 29/11/2026), avec leur statut et leurs preuves.
- Statuts : brouillon → en_attente → valide → publie → archive. **Seul « publie » s'affiche**, et un témoignage exige en plus une `consent_ref`.

Pour publier :

```
python3 _projet/build/v2_build.py .
python3 _projet/build/seo_meta.py .
```

Il faut ensuite retirer la page 14-companies du noindex (automatique) et l'ajouter au sitemap.

## 3. AI Skills identifiées (statuts)

| Statut | Nombre | Compétences |
|---|---|---|
| En production (dans un produit disponible) | 8 | Architecture multi-agents, Développement d'agents IA, Développement d'API IA, Workflows intelligents, Développement SaaS, Génération de rapports, Monitoring des performances, Gestion des risques |
| Développé (prêt à déployer) | 13 | Architecture IA, Multi-modèles, Routage intelligent, Orchestration, Gestion du contexte, Automatisation des processus, Automatisation des processus métiers, Optimisation des tokens, Réduction des coûts API, Routage selon performances, Évaluation qualité, Optimisation infrastructure, Gestion des accès |
| En test (bêta) | 1 | Supervision des agents (SaaS Control Tower) |
| En développement / démonstration | 5 | Automatisation documentaire, OCR intelligent, Classification, Extraction de données, Traçabilité (Filewit AI à venir) |
| Expertise (prestation, sans actif publié) | 3 | Intégration de LLM, Sécurité des données, Gouvernance IA |
| **Livré chez un client** | **0** | Aucune livraison documentée et autorisée |

Les statuts reprennent ceux déjà publiés sur le site (galerie des Skills, pages produit). Aucun n'a été rehaussé.

## 4. Informations manquantes (à fournir par ZirconAI)

Pour chacune des 14 entreprises :
1. Preuve d'accompagnement (contrat, bon de commande ou facture) : référence interne.
2. Nom réel, et accord écrit pour le publier (sinon « Entreprise 0X »).
3. Secteur confirmé.
4. Période, nature (conseil / développement spécifique / SaaS), produit utilisé le cas échéant.
5. Problématique, situation initiale, objectif.
6. Compétences mobilisées, solutions, technologies, livrables (skills, agents, workflows).
7. Résultats opérationnels et économiques, avec leur type (constaté / estimé / potentiel / objectif), leur source et leur période.
8. Pour le ROI : temps avant / après, opérations automatisées, heures économisées, coûts avant / après, coûts d'implémentation, d'infrastructure, d'API / tokens et de maintenance, revenus supplémentaires attribuables.
9. Témoignages : propos exacts, auteur, fonction, date et canal de recueil.

## 5. Autorisations nécessaires

Pour chaque client, des autorisations **écrites et distinctes** pour :
- la publication du nom ;
- l'affichage du logo ;
- la publication des résultats chiffrés ;
- la publication de chaque témoignage (texte validé, supports, durée, droit de retrait) ;
- la publication d'une étude de cas, anonymisée ou non.

Le modèle de consentement figure sur `/temoignages#collecte`.

## 6. Tests effectués

- Build complet : 32 pages générées, puis méta SEO appliquées à 34 pages.
- Navigateur headless (Chrome) sur les 6 pages et sur l'accueil :
  - aucune erreur JavaScript ;
  - aucune ressource locale en erreur (seules les polices Google sont bloquées par le bac à sable de test) ;
  - pas de débordement horizontal à 390 px ;
  - menu sans débordement à 1 100, 1 200 et 1 280 px.
- Les blocs JSON-LD de toutes les pages testées se parsent sans erreur (validation syntaxique).
- Simulateur avec les valeurs d'exemple (10 personnes, 45 €/h, 5 h/sem., 30 %, 30 000 €, 500 €/mois) :
  - 65 h libérées par mois ;
  - 2 925 € d'économies mensuelles brutes ;
  - 2 425 € de gain net mensuel ;
  - ROI de 97 % ;
  - retour en 12,4 mois.

  Ces résultats ont été vérifiés à la main. Les cas « valeur invalide » et « gain négatif » (« Non atteint ») ont aussi été testés.
- Filtres de la matrice : 30 compétences au total, 5 en développement, 1 en gouvernance + développement.
- Liens internes et ancres vérifiés sur tout le site. La seule anomalie est l'ancre `#victor`, déjà présente avant ce travail : elle est gérée par JavaScript et n'a pas d'id dans la page.
- `sitemap.xml` est un XML valide.

## 7. Points d'attention

- Les réécritures d'URL propres sont à vérifier sur l'hébergement OVH après déploiement : tester `/success-stories/14-companies`.
- Le filtre secteur / compétence de la page 14-companies utilise le filtre générique du site. Si les deux rangées sont utilisées ensemble, le dernier filtre cliqué l'emporte.
- La rubrique n'existe qu'en français. Les pages EN y renvoient par des liens « (FR) ».

## 7 bis. Réalisations MCP (29/11/2026)

Deux connecteurs MCP sur mesure, déclarés livrés par ZirconAI début 2026 : une plateforme d'audit reliée à Claude, et la même plateforme reliée à ChatGPT. Le client n'est pas nommé. La compétence « Connecteurs MCP sur mesure » passe au statut « Livré chez un client ». Taux de réussite : non communiqué, donc non affiché (`CAP_DELIVERIES` dans `success_data.py`, champs `success_rate` et `success_basis`).

## 7 ter. MIE — Memory Intelligence Engine (29/11/2026)

Dépôt : https://github.com/masterzirconAI/AIOrderAndmemory (v0.1.0). Publié dans « Réalisations internes » de `/case-studies` avec le statut **prototype testé**, à la demande de ZirconAI et en cohérence avec le README du dépôt (« Foundation prototype — not a production SaaS »).

Vérifications :
- 5 tests automatisés réussis ;
- `ruff` signale 2 erreurs corrigeables automatiquement ;
- le README mentionne une intégration continue GitHub Actions, mais aucun dossier `.github` n'est présent dans le dépôt ;
- le transport MCP est prévu (V1.6), pas livré.

À mettre à jour si le moteur est déployé en production ou livré à un client.

## 8. Audit SEO / GEO (29/11/2026)

- Contrôle des 38 pages : titres et descriptions uniques et dans les longueurs recommandées, une seule balise H1 par page, URL canonique, langue déclarée, images avec texte alternatif, données structurées valides.
- Titres principaux (H1) réécrits pour contenir les mots-clés recherchés : « Agents IA » (équipe IA), « Écosystème technologique IA », « Méthode de transformation IA », « Cybersécurité de l'IA », « entreprise d'intelligence artificielle basée à Paris » (à propos).
- Titre de l'accueil : ajout de la localisation « à Paris ».
- FAQ citables (FAQPage) ajoutées sur `/success-stories` (entreprises accompagnées, types de projets, mesure des résultats) et sur la page fondateur (fondateur, créateur de Victor, certifications).
- robots.txt : ajout de MistralAI-User (Le Chat), DuckAssistBot (DuckDuckGo AI) et Meta-ExternalFetcher (Meta AI). ChatGPT, Claude, Perplexity, Gemini, Copilot (Bingbot), Apple et Amazon étaient déjà autorisés.
- Reste à traiter : `aboutme.html` n'a ni description, ni URL canonique, ni directive robots, et contient le nom du fondateur.
