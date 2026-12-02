-- Tighten direct API roles and future-object defaults in public.
-- Supabase browser roles should receive only explicit privileges (normally SELECT)
-- on tables that have an appropriate RLS policy. They must never inherit
-- TRUNCATE, REFERENCES, TRIGGER or MAINTAIN through PostgreSQL default ACLs.

REVOKE TRUNCATE, REFERENCES, TRIGGER, MAINTAIN
ON ALL TABLES IN SCHEMA public
FROM anon, authenticated;

-- project_task_dependencies had explicit extra grants to anon/authenticated.
-- Revoke all from anon (it had no intended access) while preserving the
-- existing authenticated SELECT grant.
REVOKE ALL PRIVILEGES
ON TABLE public.project_task_dependencies
FROM anon;

REVOKE TRUNCATE, REFERENCES, TRIGGER, MAINTAIN
ON TABLE public.project_task_dependencies
FROM authenticated;

-- Tables created by the normal migration owner (postgres) must not silently
-- grant technical or data privileges to browser roles. Each migration must
-- explicitly grant the minimum required privileges after enabling RLS.
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
REVOKE ALL ON TABLES FROM anon, authenticated;

ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
REVOKE ALL ON SEQUENCES FROM anon, authenticated;

ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
REVOKE EXECUTE ON FUNCTIONS FROM anon, authenticated;
