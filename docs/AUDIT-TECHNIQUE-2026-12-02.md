# Audit technique ZirconAI — 2 décembre 2026

## Périmètre et méthode

Audit en lecture seule du dépôt `yassineelhif5-pixel/zirconaiwebsite`, branche `feature/django-platform`, et du projet Supabase `unygwjayhkutkuciethp`. Contrôles effectués : code Django et JavaScript, configuration, CI GitHub Actions, schéma PostgreSQL, RLS, privilèges, policies, Storage, fonctions SQL, migrations et Supabase Advisors.

**Après l'audit initial, des migrations de sécurité ont été appliquées** : durcissement des privilèges publics, rôle backend NOBYPASSRLS, helpers d'identité et politiques d'écriture différenciées. Les tests SQL ont été exécutés dans des transactions annulées (ROLLBACK); aucune donnée métier de test n'a été conservée. Cet audit ne vaut pas pentest.

## Synthèse exécutive

**Statut : NO-GO pour l'ouverture publique / la production.** La fondation applicative est avancée et la protection Supabase côté Data API est globalement restrictive, mais l'environnement d'exécution Django n'est pas déployé/inspectable, le rôle PostgreSQL réel n'est pas confirmé, les tests CI ne valident pas PostgreSQL/RLS, et plusieurs intégrations essentielles sont encore désactivées.

| Domaine | Résultat observé | Statut |
|---|---|---|
| Tables publiques Supabase | 34 tables, RLS activé sur 34 | Bon |
| Accès anon aux tables publiques | Aucun privilège anon détecté | Bon |
| Écritures directes authenticated | Aucun INSERT/UPDATE/DELETE accordé aux utilisateurs authenticated | Bon |
| Policies RLS | 34 policies SELECT; Policies directes du rôle `authenticated` encore présentes sur certaines tables ne vérifient pas toutes le statut actif; les nouvelles policies backend vérifient ce statut | À corriger |
| Storage livrables | Bucket privé, limite 20 MiB, MIME allow-list, accès par membership actif + projet/organisation | Bon, à tester de bout en bout |
| Rôle DB du backend | Non vérifiable sans environnement déployé; l'exemple DATABASE_URL utilise postgres, rôle BYPASSRLS | Bloquant |
| Auth | JWT vérifié par JWKS; protection des mots de passe compromis désactivée | À corriger |
| CI | 96 tests unitaires; checks Django et syntaxe JS réussis | Partiel |
| Tests d'intégration PostgreSQL/RLS | Aucun job PostgreSQL visible dans le workflow | Manquant |
| Déploiement Vercel | Aucun projet Vercel relié au dépôt, aucune preview pour la branche | Bloquant |
| Victor AI | API/UI présentes; HIF et clé serveur non configurés dans l'exemple | Désactivé |
| Invitations | API/écran présents; service key et SMTP requis | Configuration manquante |
| Paiement SaaS | Abonnements manuels; pas de checkout, webhook, factures ou renouvellement automatique | Incomplet |
| Migrations | 12 fichiers SQL versionnés dans le dépôt contre 25 entrées d'historique Supabase | À réconcilier |

## 1. Constats critiques / élevés

### SEC-01 — Rôle PostgreSQL du backend non confirmé (CRITIQUE)

Le backend utilise `DATABASE_URL` pour ses requêtes SQL. Le fichier `backend/.env.example` propose une connexion directe avec l'utilisateur `postgres`. L'inspection PostgreSQL confirme que le rôle `postgres` a `BYPASSRLS=true`; le rôle Supabase `service_role` a également ce privilège.

Le rôle backend dédié `zirconai_backend` a été créé avec `NOBYPASSRLS`, ainsi qu'un login `zirconai_backend_login` actuellement `NOLOGIN`. Django a été adapté pour faire `SET LOCAL ROLE zirconai_backend` et définir les claims JWT vérifiés dans une transaction par requête. Le secret de connexion n'a pas été créé ni activé; la connexion réelle de l'hébergeur reste donc à configurer.

**Actions restantes :**
- générer un mot de passe unique dans un gestionnaire de secrets et activer `zirconai_backend_login`;
- configurer `DATABASE_URL` dans l'hébergeur avec ce compte dédié;
- valider la connexion réelle et les tests multi-utilisateurs dans un environnement staging;
- ne jamais utiliser `postgres` ou `service_role` comme identité applicative.

### SEC-02 — Policies RLS non uniformes sur les organisations suspendues (ÉLEVÉ)

Les 34 tables publiques ont RLS activé. Aucun accès aux tables publiques n'est accordé à `anon`; les utilisateurs `authenticated` conservent uniquement SELECT sur les tables publiques. Les privilèges techniques inutiles (TRUNCATE, TRIGGER, REFERENCES) ont été retirés et les privilèges par défaut durcis.

Cependant, 22 policies SELECT qui s'appuient sur `organization_memberships` ne vérifient pas que `organizations.status='active'`. Des membres d'une organisation suspendue/archivée peuvent donc encore lire certaines lignes directement via la Data API, même si les services du portail Django refusent l'organisation inactive.

**Actions requises :**
- décider explicitement si une suspension doit couper immédiatement tout accès aux données;
- si oui, harmoniser les policies de toutes les tables tenant-scoped pour vérifier l'organisation active;
- conserver des exceptions explicites uniquement pour les informations nécessaires à la gestion/réactivation;
- ajouter des tests RLS avec organisation active, suspendue et archivée.

Tables concernées observées : `projects`, `project_tasks`, `project_milestones`, `project_comments`, `project_decisions`, `project_deliverables`, `project_task_dependencies`, `service_requests`, `crm_contacts`, `crm_opportunities`, `applications`, `monitoring_resources`, `monitoring_events`, `incidents`, `maintenance_plans`, `alert_rules`, `ai_agent_runs`, `ai_approval_requests`, `approval_requests`, `organizations`, `audit_logs`, `victor_conversations`.

### SEC-03 — Pas de tests d'intégration DB/RLS dans la CI (ÉLEVÉ)

Le workflow GitHub installe les dépendances puis exécute `python manage.py check`, `python manage.py test authentication pilot health`, et `node --check` sur les scripts. Aucun service PostgreSQL ni environnement Supabase de test n'est défini. En l'absence de `DATABASE_URL`, Django utilise SQLite.

Le dernier workflow contrôlé a réussi avec **96 tests unitaires**. C'est positif, mais cela ne démontre pas les contraintes PostgreSQL, les triggers, les policies RLS, les transactions concurrentes, les permissions Storage ou l'isolation inter-tenant.

**Actions requises :**
- ajouter une suite d'intégration PostgreSQL isolée;
- créer des fixtures de deux organisations et plusieurs utilisateurs;
- tester explicitement les accès croisés et les organisations suspendues;
- tester les migrations depuis une base vide et depuis la version précédente;
- ajouter des tests navigateur du parcours invitation, connexion, upload/download, revue livrable et Victor.

### SEC-04 — Protection des mots de passe compromis désactivée (MOYEN)

Supabase Advisor signale `auth_leaked_password_protection`. Activer la protection contre les mots de passe compromis dans les paramètres Auth avant l'ouverture clients.

### SEC-05 — Stockage des tokens dans sessionStorage (MOYEN)

La documentation du backend indique que les tokens sont conservés dans `sessionStorage`. C'est préférable à une persistance longue dans `localStorage`, mais un script injecté (XSS) peut toujours les lire. Définir une CSP stricte, réduire les scripts tiers et étudier une architecture BFF avec cookie HttpOnly/Secure/SameSite.

## 2. Données et stockage Supabase

### Points positifs
- 34/34 tables publiques ont RLS activé.
- Aucun privilège de table `anon` détecté sur les tables publiques.
- Aucun privilège direct INSERT/UPDATE/DELETE accordé au rôle `authenticated`.
- Aucune vue dans le schéma `public` détectée.
- Aucune fonction `SECURITY DEFINER` dans le schéma `public` détectée.
- Le bucket `client-deliverables` est privé, limité à 20 MiB, avec une liste de types MIME autorisés.
- Les policies Storage SELECT/INSERT exigent un membre authentifié d'une organisation active et un chemin correspondant au couple organisation/projet.

### Points à améliorer
- Le bucket n'a pas de policy UPDATE/DELETE : confirmer que le remplacement et la suppression de fichiers sont volontairement interdits.
- Ajouter des tests d'accès Storage avec un membre autorisé, un non-membre et un membre d'une autre organisation.
- Supabase Advisor signale deux clés étrangères non indexées dans `project_risks_issues` : la FK `created_by` et la FK composite projet/organisation. Ajouter les index après validation du plan de requêtes.
- 83 index sont signalés inutilisés. Ne pas les supprimer sur cette seule base : le trafic est faible ou absent et ces index peuvent servir aux futurs parcours.

## 3. Backend, authentification et API

### Points positifs
- Vérification JWT via JWKS, issuer, audience, expiration, subject et rôle authenticated.
- Les sessions anonymes sont rejetées.
- Les accès Pilot sont vérifiés côté serveur dans `platform_pilots`.
- Le portail client vérifie l'appartenance à une organisation active et filtre les requêtes par organisation.
- Les commentaires client sont séparés des commentaires internes.
- Les chemins de livrables sont contrôlés par organisation/projet et les fichiers restent dans un bucket privé.

### À finaliser
- Le fichier de paramètres ne définit pas de throttling DRF : protéger particulièrement connexion API, invitations, demandes support et appels Victor contre l'abus.
- Ajouter les headers de production (HSTS, redirection HTTPS au niveau adapté au reverse proxy, CSP, politique de frame/referrer) et vérifier leur présence sur l'hôte réel.
- Ajouter une journalisation d'audit systématique des opérations sensibles (membres, rôles, abonnements, livrables, décisions, changements de statut).
- Définir une politique de conservation et de purge des données, notamment conversations Victor et journaux.
- Le portail renvoie tous les tasks et décisions du projet aux membres de l'organisation; le schéma ne comporte pas de champ de visibilité client sur ces éléments. Confirmer que toutes les tâches/décisions doivent être visibles aux clients ou ajouter une classification de visibilité.
- Ajouter un mécanisme de limite de taille/réponse et de budget par utilisateur/organisation pour Victor.

## 4. Modules et intégrations

### Victor AI
- Interface et API présentes, mais le HIF nécessite `VICTOR_HIF_URL` et `VICTOR_HIF_API_KEY` côté serveur.
- La documentation du dépôt HIF décrit un modèle privé mono-tenant de pilote. Ne pas exposer directement cette passerelle aux clients externes.
- Déployer une passerelle multi-tenant dédiée ou un service isolé, avec authentification, quotas, rate limiting, limites de contexte, journalisation, budgets et validation des traitements de données.
- Tester l'échec provider, les timeouts, la reprise, les conversations concurrentes et l'isolement des contextes.

### Invitations et emails
- Le service nécessite `SUPABASE_SERVICE_ROLE_KEY` côté serveur et une configuration SMTP/Auth.
- Ajouter l'URL de redirection à la liste autorisée Supabase.
- Tester invitation, expiration, réinvitation, utilisateur déjà existant, changement de rôle et retrait d'accès.
- Ne jamais exposer la service key au navigateur.

### Licences et paiements
- Les offres Starter, Demo, Growth et Growth Enterprise sont présentes.
- Les attributions sont manuelles; pas de paiement en ligne, webhook, facture, moyen de paiement ni renouvellement automatique.
- Les limites Starter/Growth/Enterprise restent à définir; les objets `features` sont encore vides pour les offres non-Demo.
- Définir les tarifs, quotas et règles de dépassement avant d'intégrer Stripe ou un autre prestataire.

### Reporting et notifications
- Le reporting Pilot et les notifications in-app sont présents.
- Les coûts issus des saisies de temps ne sont pas des factures ou revenus reconnus.
- Les notifications email/push, rapports PDF/Excel programmés et tests de délivrabilité restent à faire.

## 5. Déploiement et exploitation

- Vercel indique qu'aucun projet n'est relié à ce dépôt et qu'aucune preview n'existe pour `feature/django-platform`.
- Le backend reste isolé du site statique historique; aucune mise en production n'est confirmée.
- Aucun `vercel.json`, `Dockerfile`, `Procfile` ou manifeste de déploiement backend n'est présent dans l'arborescence inspectée.
- `pilot/config.js` référence `https://api.zirconai.fr/api`, mais le service réel et sa santé n'ont pas pu être confirmés pendant cet audit.
- Définir l'hébergement cible du backend, le pipeline de déploiement, les variables d'environnement, les domaines, le TLS, le pooler PostgreSQL et la stratégie de rollback.
- Ajouter monitoring applicatif, logs centralisés, alertes, sauvegardes et exercice de restauration.
- Exécuter UAT, tests de charge, vérification des emails, parcours complet du client et recette sécurité avant toute ouverture.

## 6. Migrations et documentation

- Le dépôt contient 12 fichiers SQL sous `backend/supabase/migrations/`; l'historique distant Supabase retourne 25 entrées.
- L'historique distant contient deux entrées nommées `project_time_tracking_and_budget_controls` et deux entrées `organization_member_resource_capacity`.
- Le document `docs/ARCHITECTURE-DJANGO-SUPABASE.md` décrit encore 21 tables, alors que le schéma actuel en expose 34.
- Réconcilier l'historique distant avec les migrations versionnées dans Git, inclure le schéma initial de manière reproductible et tester un bootstrap depuis zéro. Ne pas supprimer ni réinitialiser l'historique distant pour corriger cet écart.

## 7. Plan de remédiation recommandé

1. **Bloquant sécurité** : activer le login DB dédié dans le gestionnaire de secrets, configurer le backend et réaliser une recette staging multi-utilisateurs.
2. **Bloquant qualité** : créer une CI PostgreSQL d'intégration et des tests RLS/Storage multi-tenant.
3. **Bloquant déploiement** : choisir l'hébergement backend, lier le projet et déployer un environnement staging privé.
4. **Auth et exploitation** : activer leaked-password protection, configurer SMTP, headers, rate limits, audit logs, monitoring et sauvegardes/restauration.
5. **Produit** : définir la visibilité des tâches/décisions côté client, les quotas, les tarifs et les règles de licence.
6. **IA et paiement** : connecter une passerelle HIF multi-tenant privée et intégrer les paiements/webhooks après validation commerciale.
7. **Go Live** : UAT, tests de charge, pentest, validation sécurité et procédure de rollback.

## Conclusion

La base Supabase présente de bonnes protections d'accès direct (RLS partout, pas d'accès anon, écritures directes authentifiées révoquées, Storage privé). Le rôle RLS dédié est créé et les tests transactionnels SQL confirment qu'il n'a pas BYPASSRLS, qu'un membre ne lit pas une organisation suspendue ou étrangère, et que ses écritures sont limitées aux workflows client autorisés. Le login reste désactivé jusqu'à la configuration d'un secret et d'un hébergeur. L'absence d'environnement de staging et de tests PostgreSQL/RLS empêche de conclure à l'isolation multi-tenant en production.

**Décision : NO-GO public tant que le login DB dédié n'est pas activé dans le secret store, que le backend n'est pas déployé en staging, et que les tests d'intégration PostgreSQL/RLS et de navigateur ne sont pas passés.**
