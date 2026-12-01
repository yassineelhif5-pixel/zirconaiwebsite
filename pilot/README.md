# ZirconAI Pilot Console

Portail d'administration statique, servi depuis `/pilot/`. L'API Django reste indépendante et est appelée sur l'URL configurée dans `config.js`.

## Configuration navigateur

Modifier `config.js` :

- `apiBaseUrl` : URL HTTPS publique du backend suivie de `/api` (par défaut `https://api.zirconai.fr/api`).
- `supabaseUrl` : URL du projet Supabase.
- `supabaseAnonKey` : clé publique **publishable** (ou ancienne clé anon) du projet.

La clé publishable/anon est une clé publique prévue pour le navigateur. Ne jamais utiliser une clé `service_role`, une secret key, un mot de passe PostgreSQL ou une clé Django dans ce fichier.

## Fonctionnement

1. Le navigateur authentifie l'utilisateur avec Supabase Auth (password grant).
2. Le JWT et le refresh token sont conservés dans `sessionStorage` uniquement.
3. Le navigateur appelle `GET /api/me/` puis `GET /api/pilot/overview/` avec `Authorization: Bearer <JWT>`.
4. Django vérifie la signature et les claims JWT, puis contrôle l'entrée `platform_pilots` en base avant de renvoyer les indicateurs.

La page est `noindex` et n'expose aucune donnée métier sans autorisation API.

## Configuration Django requise

Définir `DJANGO_ALLOWED_HOSTS`, `DJANGO_SECRET_KEY`, `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_JWKS_URL`, `SUPABASE_JWT_ISSUER` et `CORS_ALLOWED_ORIGINS`. Autoriser uniquement les origines HTTPS réelles qui hébergent le portail, par exemple `https://zirconai.fr,https://www.zirconai.fr`.

Le backend doit être publié sur l'URL correspondant à `apiBaseUrl`. Configurer le reverse proxy et TLS avant d'ouvrir l'accès en production.

## État fonctionnel

La connexion, l'identité, le contrôle d'accès Pilot et les huit indicateurs de synthèse sont implémentés. Les sections Organisations, CRM, Projets et Opérations sont volontairement affichées comme « À venir » : leurs écrans et opérations CRUD ne sont pas encore livrés.
