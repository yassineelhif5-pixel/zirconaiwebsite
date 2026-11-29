# zirconai.fr — site officiel ZirconAI

Site statique HTML/CSS/JS, prêt pour un hébergement web OVH.

- La racine du dépôt est la racine du site : à associer au dossier `www` via l'intégration Git d'OVH (Web Cloud > Hébergements > Multisite > « … » > Associer Git).
- `api/contact.php` : formulaire de contact (PHP) qui envoie vers ContactAI@zirconai.fr. `.htaccess` réécrit `/api/contact` vers ce fichier.
- `_projet/` : documentation, scripts de génération, schéma backend et variantes Netlify/Cloudflare. Ce dossier est bloqué côté web par son `.htaccess`.
- `_headers` et `_redirects` ne servent que sur Netlify ou Cloudflare Pages. Sur OVH, c'est `.htaccess` qui fait le travail.

Voir `_projet/docs/DEPLOIEMENT.md` et `_projet/docs/RAPPORT-TECHNIQUE-SEO.md`.
