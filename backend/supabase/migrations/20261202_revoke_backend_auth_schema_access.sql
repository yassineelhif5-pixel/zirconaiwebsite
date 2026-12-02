-- Internal Supabase auth schema is accessed only through restricted
-- SECURITY DEFINER helpers; Django must not query auth.users directly.
REVOKE USAGE ON SCHEMA auth FROM zirconai_backend;
REVOKE SELECT (id, email) ON TABLE auth.users FROM zirconai_backend;
