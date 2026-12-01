# ZirconAI — Architecture Django / Supabase

Date: 1 December 2026
Branch: `feature/django-platform`

## Current baseline

- Public website: static HTML/CSS/JavaScript with a PHP contact endpoint, deployed independently.
- Supabase project: `unygwjayhkutkuciethp`, PostgreSQL 17, region `eu-west-1`.
- Existing database: 21 tables in `public`, RLS enabled on all 21, 21 SELECT policies observed, no public SQL functions.
- Current data snapshot: one Auth user, one enabled Pilot row, no organizations or business records.
- GitHub default branch remains `main`; all backend work is isolated on this feature branch.

## Target topology

```
Browser (existing static site)
  | HTTPS / JSON
  v
Django REST API (backend/)
  |-- Supabase Auth JWT verification (JWKS)
  |-- request validation, business services, audit events
  |-- PostgreSQL connection using server-side DATABASE_URL
  v
Supabase PostgreSQL (existing public schema + controlled extensions)
  |-- organizations / memberships / platform_pilots
  |-- projects / tasks / milestones / deliverables
  |-- CRM / service requests / maintenance
  |-- monitoring / incidents / audit / AI runs / approvals
```

Supabase Auth remains the identity provider. Django is the application/API layer, not a replacement identity store. The first implementation milestone is a health endpoint only; authenticated business APIs must not be exposed until JWT verification and tenant authorization are implemented.

## Authorization model

1. Verify Supabase access tokens using the project's published JWKS and validate signature, issuer, audience, expiry and subject.
2. Resolve the user's membership from `organization_memberships`; never trust tenant or role values supplied by the browser.
3. Resolve global Pilot authorization from `platform_pilots`; do not use editable user metadata as an authorization source.
4. Enforce organization scoping in every service and query. Keep database RLS enabled as defense in depth.
5. For operations requiring elevated database privileges, use narrowly scoped server-side code, explicit authorization checks and audit logging. Never expose a secret/service-role key to the browser.

## Existing schema handling

The current 21-table schema is already deployed and contains business relationships. Django migrations must not own or recreate these tables. The next schema work must:
- inspect all table definitions, constraints, indexes, grants and RLS policies;
- map existing tables as unmanaged Django models initially, or isolate Django-owned tables in a separate schema;
- use reviewed, additive SQL migrations for new application-owned objects;
- preserve tenant RLS and test both allowed and denied access.

## Implementation sequence

1. Bootstrap Django and health endpoint (this branch).
2. Add automated checks, environment validation and deployment settings.
3. Implement Supabase JWT authentication via JWKS and tests for invalid/expired tokens.
4. Implement Pilot and organization membership authorization.
5. Add read-only API endpoints for the Pilot dashboard.
6. Add controlled CRUD for CRM, projects and service requests.
7. Connect the existing contact form to a server-side lead endpoint; keep a safe fallback until the new endpoint is production-tested.
8. Add Victor AI orchestration and document analysis after auth, quotas, audit and approval boundaries are in place.
9. Deploy backend separately from the static site; change production routing only after acceptance tests.

## Release constraints

- Do not modify `main` or the current OVH website deployment during this phase.
- Do not create real organization/customer records as test fixtures in production.
- Do not add credentials to GitHub.
- Do not claim production readiness until CI, security tests, database policy tests and deployment checks pass.
