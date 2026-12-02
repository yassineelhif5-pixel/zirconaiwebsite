# ZirconAI Django API

This backend is introduced alongside the existing static website. It is intentionally isolated under `backend/` so the current OVH static-site deployment is not changed by this branch.

## Stack

- Python 3.12+
- Django 5.2 LTS
- Django REST Framework
- PostgreSQL hosted by Supabase
- Supabase Auth as the identity provider (JWT verification is the next implementation milestone)

## Local setup

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py runserver
```

Check `GET /api/health/`. With a PostgreSQL `DATABASE_URL`, the endpoint also performs a lightweight database connectivity check.

## Important database rule

The existing Supabase `public` schema is the source of truth for the 21 existing platform tables. Do not run `python manage.py migrate` against the hosted project yet: first map Django-owned tables and existing Supabase tables, then introduce explicit unmanaged models or a dedicated private schema. Never let Django recreate or alter the existing tables accidentally.

## Security rules

- Keep `.env`, database passwords, Supabase secret/service-role keys, and signing secrets out of Git.
- The frontend must never receive database credentials or Supabase secret/service-role keys.
- Supabase RLS remains mandatory; Django API authorization must preserve the end-user identity and tenant scope.
- The initial health endpoint is deliberately public and returns no secrets or infrastructure details.
- Authentication and business endpoints are not enabled yet.

## Authenticated endpoints

All DRF endpoints require a Supabase Auth access token in the header:

```http
Authorization: Bearer <supabase_access_token>
```

- `GET /api/me/` — returns the authenticated user's UUID and email.
- `GET /api/pilot/overview/` — global metrics, restricted to an enabled row in `public.platform_pilots`.
- `GET /api/health/` — public liveness/database connectivity check; intentionally returns no infrastructure secrets.

The JWT verifier uses the project's public JWKS and validates signature, allowed asymmetric algorithm, issuer, audience, expiry and subject. Tokens with a non-`authenticated` role or anonymous-session claim are rejected. Pilot authorization is looked up server-side from `platform_pilots`; browser-supplied role/tenant claims are not trusted.

The Pilot overview is currently an API endpoint, not yet a production admin UI. The UI and user-management actions are the next delivery stage.

## Pilot Console (frontend)

The static administration interface is in `/pilot/` and is served independently from Django. Configure `pilot/config.js` with the public Supabase URL, the project's publishable/anon key, and the HTTPS API base URL. Never put database credentials, Django secrets, Supabase secret keys or service-role keys in browser assets.

The browser authenticates through Supabase Auth and sends its short-lived access token to Django. Django validates the token and checks the Pilot registry in PostgreSQL before returning global metrics.

Because the browser and API may use different hostnames, set `CORS_ALLOWED_ORIGINS` to the exact HTTPS portal origins. Wildcard origins are intentionally not supported. Also set `DJANGO_ALLOWED_HOSTS` to the API hostnames. The default example uses `https://zirconai.fr` and `https://www.zirconai.fr`; adjust these to the actual portal hostname before deployment.

The browser keeps tokens in tab-scoped `sessionStorage`, not persistent local storage. This is not equivalent to an HttpOnly-cookie BFF architecture; deploy only with HTTPS, strict CSP, no untrusted scripts, and routine dependency/security updates. A future hardening phase should move refresh tokens to a server-managed HttpOnly Secure SameSite cookie if the hosting architecture supports it.

## Pilot CRM API

All CRM routes require a valid Supabase access token and an enabled `platform_pilots` record. The current Pilot interface manages CRM records across the platform; every contact and opportunity is associated with an active organization.

- `GET /api/pilot/crm/summary/`: global contact and opportunity counts, contacts by lifecycle status, opportunities by pipeline stage, and aggregate pipeline amount.
- `GET /api/pilot/crm/contacts/?page=1&page_size=25&search=&status=&organization_id=`: paginated contacts with optional search, lifecycle status and organization filters.
- `POST /api/pilot/crm/contacts/`: create a contact. Required: `organization_id`; at least one of first name, last name, company name or email. Optional: email, phone, lifecycle_status (`lead`, `prospect`, `customer`, `inactive`), source and owner_id.
- `PATCH /api/pilot/crm/contacts/{uuid}/`: update contact fields.
- `GET /api/pilot/crm/opportunities/?page=1&page_size=25&search=&stage=&organization_id=`: paginated opportunities and filters.
- `POST /api/pilot/crm/opportunities/`: create an opportunity. Required: `organization_id`, `name`; optional contact_id, stage (`qualification`, `discovery`, `proposal`, `negotiation`, `won`, `lost`), amount, currency, expected_close_date and owner_id.
- `PATCH /api/pilot/crm/opportunities/{uuid}/`: update opportunity fields.

Contacts and opportunities are validated against the selected organization. Linked contacts must belong to the same organization; owners must already exist in Supabase Auth. The service uses parameterized SQL and does not expose database credentials to the browser. The Pilot UI provides contact and opportunity listing, filtering, creation and CRM summary cards. Tenant-member CRM access and invitations are not part of this Pilot-only increment.

## Pilot Project Portfolio API

All project portfolio routes require a valid Supabase access token and an enabled `platform_pilots` record. The implementation uses the existing `public.projects` and `public.organizations` tables; it does not create or alter database tables.

- `GET /api/pilot/projects/summary/`: total projects, counts by status and lifecycle phase, and number of organizations with projects.
- `GET /api/pilot/projects/?page=1&page_size=25&search=&status=&lifecycle_stage=&organization_id=`: paginated project list with optional filters.
- `POST /api/pilot/projects/`: create a project. Required: `organization_id`, `code`, `name`. Optional: description, lifecycle_stage (`discovery`, `planning`, `execution`, `closure`) and status (`active`, `on_hold`, `completed`, `cancelled`). The creator is taken from the verified JWT identity.
- `PATCH /api/pilot/projects/{uuid}/`: update project code, name, description, lifecycle phase or status.

Project codes are unique within each organization. Projects can only be created for active organizations. The Pilot UI includes portfolio KPIs, text and status/phase/organization filters, project listing and a creation dialog.

The existing `projects` schema currently contains portfolio-level fields only. Detailed task planning, milestones, time tracking, budgets, assignments and tenant-member access require separate schema design and RLS policies before implementation.


## Project Execution — tâches

Les endpoints Pilot suivants permettent de suivre les tâches des projets existants :

- `GET /api/pilot/tasks/summary/` — total, répartition par statut et tâches en retard.
- `GET /api/pilot/tasks/` — liste paginée avec filtres `organization_id`, `project_id`, `status`, `priority`, `assigned_to` et `search`.
- `POST /api/pilot/tasks/` — création d'une tâche.
- `PATCH /api/pilot/tasks/{task_id}/` — mise à jour des champs autorisés, dont le statut.

Champs de création : `organization_id`, `project_id`, `title`, `description`, `milestone_id`, `status`, `priority`, `assigned_to`, `due_at`.

Règles métier : le projet doit appartenir à l'organisation active ; un jalon doit appartenir au projet ; un responsable doit être membre de l'organisation. Les valeurs de statut et priorité sont contrôlées selon les contraintes du schéma Supabase existant. Les endpoints restent réservés aux comptes Pilot.

Limites actuelles : la console Pilot permet la création, le filtrage et le changement de statut. Le Gantt, les sous-tâches, les commentaires, les pièces jointes, le suivi du temps et le portail utilisateur/client restent à développer. Aucune table ni politique RLS Supabase n'a été modifiée dans cette livraison.

## Operations / service desk endpoints

All endpoints below require an authenticated Supabase user that is enabled in `public.platform_pilots`.

- `GET /api/pilot/operations/summary/` — global counts for open/new service requests, open/critical incidents, enabled monitoring resources and maintenance due in 30 days.
- `GET /api/pilot/service-requests/` — paginated service requests; optional `search`, `status`, `priority`, `request_type`, and `organization_id` filters.
- `POST /api/pilot/service-requests/` — create a request with `organization_id`, `title`, optional `description`, `request_type` (`incident`, `service_request`, `change`, `problem`) and `priority` (`low`, `medium`, `high`, `critical`). The API generates a reference and initial status.
- `PATCH /api/pilot/service-requests/{uuid}/` — update status, priority, assignee, title or description.
- `GET /api/pilot/incidents/` — paginated incidents; optional `search`, `status`, `severity`, and `organization_id`.
- `PATCH /api/pilot/incidents/{uuid}/` — update severity and/or status. Resolving/closing stamps `resolved_at`; reopening clears it.
- `GET /api/pilot/maintenance-plans/` — read-only maintenance plan listing with optional organization/status filters.

The Pilot operations center exposes request creation, request status updates, incident triage and maintenance-plan visibility. Incident creation, alert-rule authoring, monitoring-event ingestion, maintenance-plan editing and customer-facing service desk access are separate future work. No schema migration was applied for this module; it uses the existing Supabase tables.


## Project Planning — jalons

- `GET /api/pilot/milestones/` — liste paginée avec filtres `organization_id`, `project_id`, `status` et `search`.
- `POST /api/pilot/milestones/` — création d'un jalon lié à un projet.
- `PATCH /api/pilot/milestones/{milestone_id}/` — mise à jour du nom, de la description, de la date cible ou du statut.

Statuts disponibles : `planned`, `in_progress`, `completed`, `blocked`, `cancelled`. La console affiche le nombre de tâches rattachées au jalon et le nombre de tâches terminées. Les opérations sont réservées aux comptes Pilot. La table Supabase `project_milestones` existante est réutilisée sans migration.


## Project Execution — planning Gantt

La première vue chronologique fondée sur `created_at` était provisoire et a été remplacée par la planification avancée décrite dans la section suivante. Le Gantt utilise désormais `planned_start_at` et `planned_end_at`, avec visualisation du pourcentage d'avancement. Les champs sont définis par la migration Supabase `project_execution_planning_and_dependencies`.


## Project Execution — planification avancée

La migration Supabase `project_execution_planning_and_dependencies` ajoute aux tâches les champs `planned_start_at`, `planned_end_at`, `progress_percent`, `estimated_hours` et `actual_hours`, avec contraintes de cohérence et bornes.

La table `project_task_dependencies` gère les liens entre tâches d'un même projet : `FS`, `SS`, `FF`, `SF`, décalage en jours, unicité des liens et contrôle anti-cycle par trigger PostgreSQL. RLS est activé avec une politique SELECT limitée aux membres de l'organisation ; seul SELECT est accordé au rôle `authenticated`. Les écritures restent via l'API Pilot côté serveur.

L'API tâches accepte et renvoie les champs de planification. Endpoints dépendances :
- `GET /api/pilot/task-dependencies/?project_id={uuid}`
- `POST /api/pilot/task-dependencies/` avec `project_id`, `predecessor_task_id`, `successor_task_id`, `dependency_type` et `lag_days`
- `DELETE /api/pilot/task-dependencies/{uuid}/`

La vue Gantt s'appuie maintenant sur les dates planifiées et affiche l'avancement. Les règles calendaires (jours ouvrés, jours fériés), le recalcul automatique des dates selon les dépendances et l'édition par glisser-déposer restent à venir.

## Client Portal & Victor AI

The customer interface is available at `/client/`. It reuses the public Supabase Auth configuration from `pilot/config.js`; no service-role key or database credential is sent to the browser.

Customer API routes (Supabase JWT required):
- `GET /api/client/organizations/` — active organizations for the signed-in user.
- `GET /api/client/overview/?organization_id={uuid}` — tenant-scoped KPIs.
- `GET /api/client/projects/?organization_id={uuid}` and `GET /api/client/projects/{uuid}/?organization_id={uuid}` — projects, tasks, milestones, client-visible comments, decisions and deliverable metadata.
- `POST /api/client/projects/{uuid}/comments/` — add a client-visible project comment.
- `POST /api/client/deliverables/{uuid}/decision/` — approve or reject an `in_review` deliverable. Only `owner`, `admin`, `client_admin` and `project_manager` memberships can decide.
- `GET|POST /api/client/service-requests/` — list the signed-in user's requests or create a request in the active tenant.
- `GET /api/victor/conversations/?organization_id={uuid}`, `GET /api/victor/conversations/{uuid}/?organization_id={uuid}`, `POST /api/victor/chat/` — user-owned conversation history and chat.

Every data operation checks the signed-in user's active organization membership server-side. Project IDs, organization IDs and conversation IDs are validated together; client requests cannot select another tenant. Internal project comments are excluded from client responses. The object key is returned only as a storage identifier, never as a public URL. Downloads use the authenticated Storage endpoint and the private bucket's organization/project RLS policies; no public object URL is created.

### Victor / HIF connection

Victor calls the existing [SmartAIModelsRouters HIF gateway](https://github.com/yassineelhif5-pixel/SmartAIModelsRouters) REST endpoint `POST /v1/run`. Configure these server-only environment variables on the Django API:
- `VICTOR_HIF_URL=https://<private-hif-host>/v1/run`
- `VICTOR_HIF_API_KEY=<HIF_GATEWAY_API_KEY>`

Each Victor turn sends the authorized project context and a bounded conversation transcript; the HIF gateway key is never exposed to the client. The HIF repository documents a **single-tenant private-pilot security model**, so keep it network-restricted and private. Do not expose it directly to customers or treat it as a production multi-tenant control plane. Configure a dedicated/private gateway and validate its deployment, TLS, rate limits, budgets and data-processing terms before enabling Victor for external customers. If these variables are absent, Victor reports that its AI provider is not configured rather than returning a fabricated answer.

### Database migration

The SQL migration is versioned under `backend/supabase/migrations/20261201_client_portal_victor.sql`. It creates client-visible comments and Victor conversation/message storage, enables RLS, and grants authenticated browser clients SELECT only. Writes are performed by the Django API after membership and ownership checks. The migration and an additional privilege-tightening migration have been applied to the configured Supabase project.

### Current boundaries

The portal provides project overview, tasks, milestones, decision log, client-visible comments, deliverable upload/download and review decisions, subscription summary, and service requests. File transfer uses the private Storage bucket and authenticated tenant policies. The invitation API and acceptance page are implemented, but real invitation emails require the server-side Supabase service key, an approved redirect URL, and a working Auth SMTP/provider configuration. In-app notifications and end-to-end browser testing against a deployed API remain separate steps. Victor's UI/API is implemented, but live model responses remain disabled until the private HIF endpoint and server-side key are configured. Do not deploy the client portal publicly until the Django database role, RLS bypass behavior, tenant isolation, CORS/CSP, and storage policies have been verified in a staging environment.

Security follow-up: the existing task-dependency trigger now has a fixed `search_path` via `20261201_harden_dependency_trigger_search_path.sql`. The Supabase security check no longer reports that function. One project-level warning remains: leaked-password protection is disabled in Supabase Auth; enable it in the Auth password-security settings before opening customer registration.

### Private client deliverables storage

The `client-deliverables` Supabase Storage bucket is private with a 20 MiB per-file limit and a restricted document/image MIME allow-list. Object names use `{organization_uuid}/{project_uuid}/{generated_filename}`; Storage SELECT and INSERT policies require an active Supabase-authenticated organization membership and a project belonging to that same organization. No public object URLs are created. The portal uploads using the user's Supabase access token, then creates an `in_review` row in `project_deliverables`; downloads use the authenticated Storage endpoint. The bucket and policies are provisioned by `backend/supabase/migrations/20261201_client_portal_private_deliverables.sql`.

### Pilot organization invitations

The Pilot Console supports email invitations through `POST /api/pilot/organizations/{organization_id}/invitations/`. Configure `SUPABASE_SERVICE_ROLE_KEY` and (optionally) `SUPABASE_INVITE_REDIRECT_URL` as server-only Django environment variables. The service key must never be copied into `pilot/config.js` or exposed to browsers. Existing Supabase users are attached directly by their Auth UUID; new users are invited through the Supabase Auth Admin API and then attached to the organization. Invitations are restricted to active organizations and valid existing organization roles. The configured redirect URL must be added to the Supabase Auth redirect allow-list and point to the included password setup / invitation acceptance screen.

The invitation redirect now targets `https://zirconai.fr/client/accept-invite.html`. This page supports Supabase invitation callback links (access-token fragment) and token-hash verification, then lets the invited user set a password before entering the customer portal. Add this exact URL to Supabase Auth's allowed redirect URLs and configure the invitation email template to use the standard confirmation URL. The invitation API still requires the server-only `SUPABASE_SERVICE_ROLE_KEY`; no actual invitation email can be sent until that secret and SMTP/provider settings are configured.

## SaaS licensing foundation

The subscription module defines the Starter, Demo, Growth and Growth Enterprise catalog and organization-level entitlements. Demo is seeded with a 3-day trial and a maximum of 3 schedulers. Pilot APIs list plans/subscriptions, manually assign a plan and update subscription status. Expired Demo trials are marked expired when subscriptions are queried. The client API exposes the signed-in member's organization subscription and plan limits. The schema uses RLS and authenticated SELECT-only access; writes are made by the Django backend. This is a licensing foundation, not payment processing: no Stripe checkout, invoices, payment methods, automatic renewals or configured pricing are included. Starter/Growth/Enterprise quotas remain unset until product pricing and limits are approved.

## Project time tracking and budgets

The project execution increment adds `project_time_entries` and `project_budgets`. Time entries are scoped to a project and organization with composite foreign keys, require the recorded user to be an organization member, and may reference a task belonging to that project. Entries support date, hours, billable flag, optional hourly rate and description. A database trigger recomputes `project_tasks.actual_hours` from recorded entries. Cost totals are explicitly marked incomplete while any entry has no hourly rate; budget consumption is not reported as complete in that case. Pilot APIs provide time-entry CRUD, project financial summaries and budget upsert. Authenticated client members have SELECT-only RLS access; writes are server-side. The Pilot Console includes a time and budget workspace. This increment does not yet include a business calendar, holidays, automatic dependency scheduling, resource capacity planning, critical-path calculation or drag-and-drop Gantt.

### Critical path

The Gantt workspace can calculate a project critical path using the task durations (planned calendar dates, or estimated hours converted at 8 hours per calendar day when dates are absent) and FS, SS, FF and SF dependencies with lag days. The calculation performs a topological forward pass and backward pass, returns early/late dates and total float, and highlights zero-float tasks in the Gantt view. Cycles or cross-project dependency references are rejected. The current algorithm uses calendar days, not working-day calendars or holidays.

### Organization business calendars

Each organization can define an IANA timezone, working weekdays (ISO 1–7) and dated holidays. Pilot APIs and the Gantt calendar panel manage these settings. Critical-path calculations now use the organization's working days and holiday exclusions; organizations without a saved calendar use Monday–Friday and no additional holidays. Calendar reads are RLS-scoped to active organization members and browser clients have SELECT-only grants.

## Resource capacity and workload

The resource planning increment adds per-member daily capacity settings (default 8 hours/day) and an organization-level workload API. Workload is calculated from assigned tasks with planned start/end dates and estimated hours, distributed evenly across the task's working days using the organization's business calendar and holidays. Days exceeding a member's configured capacity are flagged. Assigned tasks missing planned dates or estimates are reported separately. Pilot-only APIs manage capacity and return workload for a maximum 367-calendar-day window; authenticated organization members have SELECT-only RLS access to capacity rows.

Gantt scheduling: tasks with planned dates can now be moved by dragging their row to a target date. The backend validates the changed schedule against all connected FS/SS/FF/SF dependency constraints using the organization's working calendar and holidays; incompatible moves are rejected. The Gantt chart clears its previous critical-path overlay after a successful move, so the user must recalculate it.

## Pilot reporting

The reporting module provides cross-tenant platform KPIs, organization-level summaries and project-level delivery/financial summaries. It includes active organizations, projects, tasks, overdue work, open service requests, deliverables awaiting review, tracked time, priced time-entry costs, unpriced time entries, budget amounts and project progress. Pilot-only endpoints are exposed under `/api/pilot/reports/`; the Pilot Console provides searchable tables and CSV exports. Tracked cost represents time-entry cost data, not invoices or recognized revenue.

### In-app client notifications

The `user_notifications` table stores organization-scoped notifications for project comments, new service requests and submitted deliverables. Notifications are created for relevant organization roles, excluding the actor, and can be listed or marked read by the authenticated recipient. RLS exposes only each user's own notifications; browser clients have SELECT-only table grants and state changes go through the client API. The customer portal includes an activity center and unread count. Email delivery and push notifications are not part of this module.

## Project risk and issue register

Pilot-only endpoints are exposed at `/api/pilot/project-risks/` and `/api/pilot/project-risks/{id}/`. Each risk or issue is bound to an existing project and organization, may be assigned only to a member of that organization, and records probability and impact from 1 to 5. PostgreSQL calculates the risk score (probability × impact). The Pilot Console lists risks/issues, filters by type, allows creation, status changes and deletion. Access requires an authenticated Pilot account. The table is member-readable through RLS; direct browser writes are revoked.


## Dedicated Django database role and RLS context

The Django API must not connect as `postgres` or `service_role`. Supabase now has two roles:
- `zirconai_backend`: dedicated `NOLOGIN`, `NOBYPASSRLS` role with narrowly scoped server-side table privileges and explicit RLS policies.
- `zirconai_backend_login`: login identity, currently created as `NOLOGIN`; it is a member of `zirconai_backend` and is intended for the Django `DATABASE_URL`.

The JWT authentication class switches to `zirconai_backend` with `SET LOCAL ROLE` inside a per-request database transaction, then sets the verified Supabase `sub` claim using transaction-local settings. RLS policies use that identity and enforce active organization membership; Pilot requests are checked against `platform_pilots`. The app role has `BYPASSRLS=false`.

**Before deploying Django**, generate a unique database password in a secret manager and enable the login role in the Supabase SQL Editor (replace the placeholder; do not commit it):

```sql
ALTER ROLE zirconai_backend_login LOGIN PASSWORD '<GENERATED-STRONG-PASSWORD>';
```

Then set `DATABASE_URL` in the backend hosting secret store to the dedicated login, using the actual direct or session-pooler host/port from the Supabase dashboard. The password must be URL-encoded if it contains reserved URL characters. Do not use the `postgres` password or the Supabase service-role key.

The login role is intentionally left disabled until that secret is provisioned. Do not expose this database URL to browser code. Authenticated API views require PostgreSQL and transaction-scoped identity context; production startup rejects SQLite and a non-dedicated database username.


## Backend write authorization under RLS

The `zirconai_backend` PostgreSQL role is `NOBYPASSRLS`. RLS policies are role-specific:
- Active organization members can read only their organization data.
- Pilot can administer platform and operational records.
- Client members can create only their own client-visible project comments and service requests, and submit deliverables for review within their active organization.
- Deliverable decisions are limited to owner, admin, client_admin and project_manager roles.
- Notifications are private to the recipient; the backend may create a notification only for an existing member of the same active organization.
- Victor conversations and messages are restricted to the signed-in conversation owner.

Do not add broad `FOR ALL` policies for the backend role to tenant tables. Add explicit read and write policies for each business workflow.
