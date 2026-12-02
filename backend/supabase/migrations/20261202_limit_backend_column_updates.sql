REVOKE UPDATE ON TABLE public.user_notifications FROM zirconai_backend;
GRANT UPDATE (read_at) ON TABLE public.user_notifications TO zirconai_backend;

REVOKE UPDATE ON TABLE public.project_deliverables FROM zirconai_backend;
GRANT UPDATE (status, approved_by, approved_at)
ON TABLE public.project_deliverables TO zirconai_backend;

DROP POLICY IF EXISTS members_read_own_memberships ON public.organization_memberships;
CREATE POLICY members_read_own_memberships ON public.organization_memberships
FOR SELECT TO authenticated
USING (user_id=(SELECT auth.uid())
  AND zirconai_private.current_user_can_access_org(organization_id));
