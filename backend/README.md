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
