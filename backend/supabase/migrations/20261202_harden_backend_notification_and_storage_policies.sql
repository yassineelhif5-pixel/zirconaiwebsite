-- Backend may enumerate org memberships for notification fan-out.
DROP POLICY IF EXISTS zirconai_backend_read_org_memberships_for_notifications
ON public.organization_memberships;
CREATE POLICY zirconai_backend_read_org_memberships_for_notifications
ON public.organization_memberships FOR SELECT TO zirconai_backend
USING (public.zirconai_backend_can_access_org(organization_id));

-- Notifications are private to the recipient, but server-side fan-out may
-- create them for another member of the same active organization.
DROP POLICY IF EXISTS zirconai_backend_notifications_owner ON public.user_notifications;
DROP POLICY IF EXISTS zirconai_backend_notifications_read ON public.user_notifications;
DROP POLICY IF EXISTS zirconai_backend_notifications_insert ON public.user_notifications;
DROP POLICY IF EXISTS zirconai_backend_notifications_update ON public.user_notifications;
DROP POLICY IF EXISTS zirconai_backend_notifications_delete ON public.user_notifications;

CREATE POLICY zirconai_backend_notifications_read ON public.user_notifications
FOR SELECT TO zirconai_backend
USING (user_id = public.zirconai_backend_user_id()
 AND public.zirconai_backend_can_access_org(organization_id));

CREATE POLICY zirconai_backend_notifications_insert ON public.user_notifications
FOR INSERT TO zirconai_backend
WITH CHECK (public.zirconai_backend_can_access_org(organization_id)
 AND EXISTS (SELECT 1 FROM public.organization_memberships m
   WHERE m.organization_id=user_notifications.organization_id
     AND m.user_id=user_notifications.user_id));

CREATE POLICY zirconai_backend_notifications_update ON public.user_notifications
FOR UPDATE TO zirconai_backend
USING (user_id = public.zirconai_backend_user_id()
 AND public.zirconai_backend_can_access_org(organization_id))
WITH CHECK (user_id = public.zirconai_backend_user_id()
 AND public.zirconai_backend_can_access_org(organization_id));

CREATE POLICY zirconai_backend_notifications_delete ON public.user_notifications
FOR DELETE TO zirconai_backend
USING (user_id = public.zirconai_backend_user_id()
 AND public.zirconai_backend_can_access_org(organization_id));

CREATE OR REPLACE FUNCTION public.zirconai_backend_find_auth_user_by_email(target_email text)
RETURNS TABLE(user_id uuid, email text)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $function$
  SELECT u.id, u.email FROM auth.users u
  WHERE lower(u.email) = lower(target_email)
    AND public.zirconai_backend_is_pilot()
  LIMIT 1;
$function$;

DROP POLICY IF EXISTS zirconai_backend_read_deliverable_objects ON storage.objects;
CREATE POLICY zirconai_backend_read_deliverable_objects ON storage.objects
FOR SELECT TO zirconai_backend
USING (bucket_id='client-deliverables'
 AND array_length(storage.foldername(name),1)=2
 AND EXISTS (SELECT 1 FROM public.projects p
   WHERE p.id::text=split_part(storage.objects.name,'/',2)
     AND p.organization_id::text=split_part(storage.objects.name,'/',1)
     AND public.zirconai_backend_can_access_org(p.organization_id)));

ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
GRANT USAGE, SELECT ON SEQUENCES TO zirconai_backend;
