# Déploiement du site ZirconAI

## Structure du projet

```
zirconai-site/
├── public/                  ← le site statique (à publier)
│   ├── _headers, _redirects ← en-têtes de sécurité et redirections 301 (Netlify et Cloudflare Pages)
│   ├── .htaccess            ← équivalent pour un hébergement Apache
│   ├── robots.txt, sitemap.xml, llms.txt
│   └── assets/              ← zc-site.css, zc-site.js (navigation, équipe IA, formulaire), zc-assistant.js (Victor)
├── functions/api/contact.js ← formulaire de contact pour Cloudflare Pages
├── netlify/                 ← formulaire de contact pour Netlify
├── netlify.toml
├── workers/agents/          ← passerelle optionnelle des agents IA (Cloudflare Worker)
├── backend/schema.sql       ← schéma de référence de la plateforme d'agents et de Skills
└── docs/
```

## Option A : Netlify

1. Créez un site depuis ce dossier (ou un dépôt Git). `netlify.toml` publie `public/` et déploie la fonction `/api/contact`.
2. Dans Site settings > Environment variables, ajoutez :
   - `RESEND_API_KEY` : clé API Resend (offre gratuite) ;
   - `CONTACT_TO` = `ContactAI@zirconai.fr` ;
   - `CONTACT_FROM` = `ZirconAI <noreply@zirconai.fr>` (domaine `zirconai.fr` vérifié dans Resend).

## Option B : Cloudflare Pages

1. Créez un projet Pages avec comme répertoire de sortie `public`. Le dossier `functions/` est détecté automatiquement.
2. Ajoutez les mêmes variables (`RESEND_API_KEY` en tant que secret).
3. Optionnel :
   - liez un namespace KV nommé `RATE_LIMIT`, pour une limite de débit fiable (5 envois par 10 minutes et par IP) ;
   - activez **Turnstile** : renseignez la clé du site dans l'attribut `data-sitekey` de `contact.html` et `en-contact.html`, ajoutez `<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>` à ces deux pages, puis définissez le secret `TURNSTILE_SECRET`.

## Option C : OVH (hébergement web) via GitHub — configuration de ce dépôt

1. Dans l'espace client OVH : Web Cloud → Hébergements → votre hébergement → onglet **Multisite** → « … » sur zirconai.fr → **Associer Git**.
2. Renseignez le dépôt `yassineelhif5-pixel/zirconaiwebsite` et la branche `main`. Si le dépôt est privé, ajoutez à GitHub la clé SSH fournie par OVH.
3. Ajoutez le webhook proposé par OVH dans GitHub (Settings → Webhooks) pour que chaque push mette le site à jour. Sinon, utilisez le bouton « Déployer Git ».
4. Activez le certificat SSL gratuit (Let's Encrypt). `.htaccess` force ensuite https et l'adresse sans www.
5. Formulaire de contact : `api/contact.php` envoie via la fonction `mail()` d'OVH. Pour une bonne délivrabilité, l'expéditeur `noreply@zirconai.fr` doit être une adresse de votre domaine : créez-la ou changez `from` dans `api/config.php`. Faites ensuite un test d'envoi.
6. Le dossier `_projet/` est bloqué côté web par son propre `.htaccess`.

## Sécurité du formulaire

Le formulaire est protégé de plusieurs façons :
- validation côté serveur de tous les champs, avec une liste fermée de domaines d'intérêt ;
- consentement RGPD obligatoire ;
- champ piège invisible (honeypot) contre les robots ;
- vérification de l'origine des requêtes ;
- limitation de débit ;
- Turnstile en option ;
- échappement HTML du contenu des e-mails.

Aucune clé n'est présente dans le code envoyé au navigateur. L'ancienne configuration EmailJS (clés publiques dans la page) a été supprimée.

## Après le déploiement

1. Testez le formulaire. Un message doit arriver sur ContactAI@zirconai.fr, avec l'adresse du visiteur en « Répondre à ».
2. Soumettez `https://zirconai.fr/sitemap.xml` dans Google Search Console et Bing Webmaster Tools.
3. Vérifiez les redirections : `/saas.html` doit mener vers `/produits.html`.
4. **Ne publiez jamais l'ancien dossier `old/` (WordPress).** Son `wp-config.php` contient des identifiants de base de données : changez ce mot de passe s'il a déjà été en ligne.

## Ouvrir la conversation d'un agent

1. Déployez `workers/agents/agents-worker.js` (son en-tête contient le `wrangler.toml`).
2. Dans `public/assets/zc-assistant.js`, renseignez `ENDPOINT` avec l'URL du Worker. Ajoutez cette URL à `connect-src` dans `_headers` et dans la balise CSP des pages.
3. Ajoutez l'agent à `ENABLED_AGENTS` (variable du Worker) et passez son `status` à `"available"` dans `build/v2_agents.py` puis relancez `python3 build/v2_build.py public`, ou directement dans les pages Équipe IA.

Règle : un agent n'est affiché « Disponible » que si son service répond réellement.
