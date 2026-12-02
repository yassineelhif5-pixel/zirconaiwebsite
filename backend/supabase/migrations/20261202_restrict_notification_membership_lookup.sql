CREATE OR REPLACE FUNCTION public.zirconai_backend_is_org_member(target_org uuid,target_user uuid)
RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $function$
  SELECT EXISTS (SELECT 1 FROM public.organization_memberships m
    JOIN public.organizations o ON o.id=m.organization_id
    WHERE m.organization_id=target_org AND m.user_id=target_user
      AND o.status='active');
$function$;

CREATE OR REPLACE FUNCTION public.zirconai_backend_notification_recipients(
  target_org uuid,target_roles text[],excluded_user uuid DEFAULT NULL
)
RETURNS TABLE(user_id uuid)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $function$
  SELECT m.user_id FROM public.organization_memberships m
  WHERE m.organization_id=target_org AND m.role=ANY(target_roles)
    AND (excluded_user IS NULL OR m.user_id<>excluded_user)
    AND public.zirconai_backend_can_access_org(target_org);
$function$;

REVOKE ALL ON FUNCTION public.zirconai_backend_is_org_member(uuid,uuid) FROM PUBLIC,anon,authenticated;
REVOKE ALL ON FUNCTION public.zirconai_backend_notification_recipients(uuid,text[],uuid) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.zirconai_backend_is_org_member(uuid,uuid) TO zirconai_backend;
GRANT EXECUTE ON FUNCTION public.zirconai_backend_notification_recipients(uuid,text[],uuid) TO zirconai_backend;

DROP POLICY IF EXISTS zirconai_backend_read_org_memberships_for_notifications ON public.organization_memberships;
DROP POLICY IF EXISTS zirconai_backend_notifications_insert ON public.user_notifications;
CREATE POLICY zirconai_backend_notifications_insert ON public.user_notifications
FOR INSERT TO zirconai_backend
WITH CHECK (public.zirconai_backend_can_access_org(organization_id)
  AND public.zirconai_backend_is_org_member(organization_id,user_id));
