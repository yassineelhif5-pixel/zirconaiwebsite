-- Identity helpers: SECURITY DEFINER functions have an empty search_path
-- and are callable only by the dedicated Django role.
CREATE OR REPLACE FUNCTION public.zirconai_backend_user_id()
RETURNS uuid LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $function$ SELECT auth.uid(); $function$;

CREATE OR REPLACE FUNCTION public.zirconai_backend_find_auth_user_by_email(target_email text)
RETURNS TABLE(user_id uuid, email text)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $function$
  SELECT u.id, u.email FROM auth.users u
  WHERE lower(u.email) = lower(target_email)
    AND public.zirconai_backend_is_pilot()
  LIMIT 1;
$function$;

REVOKE ALL ON FUNCTION public.zirconai_backend_user_id() FROM PUBLIC, anon, authenticated;
REVOKE ALL ON FUNCTION public.zirconai_backend_find_auth_user_by_email(text) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.zirconai_backend_user_id() TO zirconai_backend;
GRANT EXECUTE ON FUNCTION public.zirconai_backend_find_auth_user_by_email(text) TO zirconai_backend;

DROP POLICY IF EXISTS zirconai_backend_read_memberships ON public.organization_memberships;
CREATE POLICY zirconai_backend_read_memberships ON public.organization_memberships
FOR SELECT TO zirconai_backend
USING (user_id = public.zirconai_backend_user_id() OR public.zirconai_backend_is_pilot());
DROP POLICY IF EXISTS zirconai_backend_manage_memberships ON public.organization_memberships;
CREATE POLICY zirconai_backend_manage_memberships ON public.organization_memberships
FOR ALL TO zirconai_backend USING (public.zirconai_backend_is_pilot())
WITH CHECK (public.zirconai_backend_is_pilot());

DROP POLICY IF EXISTS zirconai_backend_read_self_pilot ON public.platform_pilots;
CREATE POLICY zirconai_backend_read_self_pilot ON public.platform_pilots
FOR SELECT TO zirconai_backend USING (user_id = public.zirconai_backend_user_id());

DROP POLICY IF EXISTS zirconai_backend_notifications_owner ON public.user_notifications;
CREATE POLICY zirconai_backend_notifications_owner ON public.user_notifications
FOR ALL TO zirconai_backend
USING (user_id = public.zirconai_backend_user_id() AND public.zirconai_backend_can_access_org(organization_id))
WITH CHECK (user_id = public.zirconai_backend_user_id() AND public.zirconai_backend_can_access_org(organization_id));

DROP POLICY IF EXISTS zirconai_backend_victor_conversations_owner ON public.victor_conversations;
CREATE POLICY zirconai_backend_victor_conversations_owner ON public.victor_conversations
FOR ALL TO zirconai_backend
USING (user_id = public.zirconai_backend_user_id() AND public.zirconai_backend_can_access_org(organization_id))
WITH CHECK (user_id = public.zirconai_backend_user_id() AND public.zirconai_backend_can_access_org(organization_id));

DROP POLICY IF EXISTS zirconai_backend_victor_messages_owner ON public.victor_messages;
CREATE POLICY zirconai_backend_victor_messages_owner ON public.victor_messages
FOR ALL TO zirconai_backend
USING (EXISTS (
  SELECT 1 FROM public.victor_conversations c
  WHERE c.id = conversation_id AND c.user_id = public.zirconai_backend_user_id()
    AND public.zirconai_backend_can_access_org(c.organization_id)
))
WITH CHECK (EXISTS (
  SELECT 1 FROM public.victor_conversations c
  WHERE c.id = conversation_id AND c.user_id = public.zirconai_backend_user_id()
    AND public.zirconai_backend_can_access_org(c.organization_id)
));

DROP POLICY IF EXISTS zirconai_backend_audit_read ON public.audit_logs;
CREATE POLICY zirconai_backend_audit_read ON public.audit_logs
FOR SELECT TO zirconai_backend
USING (
  public.zirconai_backend_is_pilot()
  OR EXISTS (
    SELECT 1 FROM public.organization_memberships m
    WHERE m.organization_id = audit_logs.organization_id
      AND m.user_id = public.zirconai_backend_user_id()
      AND m.role IN ('owner','pilot','admin')
  )
);
