-- Dedicated RLS-enforced database role for the Django API.
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='zirconai_backend') THEN
    CREATE ROLE zirconai_backend NOLOGIN NOINHERIT NOBYPASSRLS;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='zirconai_backend_login') THEN
    CREATE ROLE zirconai_backend_login NOLOGIN INHERIT NOBYPASSRLS;
  END IF;
END $$;

GRANT zirconai_backend TO zirconai_backend_login;
GRANT USAGE ON SCHEMA public, storage TO zirconai_backend;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO zirconai_backend;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO zirconai_backend;
GRANT SELECT ON storage.objects TO zirconai_backend;
REVOKE INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER
ON TABLE public.platform_pilots FROM zirconai_backend;
GRANT SELECT ON TABLE public.platform_pilots TO zirconai_backend;

ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO zirconai_backend;
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
GRANT USAGE, SELECT ON SEQUENCES TO zirconai_backend;

CREATE OR REPLACE FUNCTION public.zirconai_backend_is_pilot()
RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $function$
  SELECT EXISTS (
    SELECT 1 FROM public.platform_pilots p
    WHERE p.user_id = auth.uid() AND p.enabled = true
  );
$function$;

CREATE OR REPLACE FUNCTION public.zirconai_backend_can_access_org(target_org uuid)
RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $function$
  SELECT public.zirconai_backend_is_pilot()
      OR EXISTS (
        SELECT 1 FROM public.organization_memberships m
        JOIN public.organizations o ON o.id = m.organization_id
        WHERE m.organization_id = target_org
          AND m.user_id = auth.uid() AND o.status = 'active'
      );
$function$;

REVOKE ALL ON FUNCTION public.zirconai_backend_is_pilot() FROM PUBLIC, anon, authenticated;
REVOKE ALL ON FUNCTION public.zirconai_backend_can_access_org(uuid) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.zirconai_backend_is_pilot() TO zirconai_backend;
GRANT EXECUTE ON FUNCTION public.zirconai_backend_can_access_org(uuid) TO zirconai_backend;

DO $$
DECLARE t text;
BEGIN
  FOREACH t IN ARRAY ARRAY[
    'ai_agent_runs','ai_approval_requests','alert_rules','applications',
    'approval_requests','crm_contacts','crm_opportunities','incidents',
    'maintenance_plans','monitoring_events','monitoring_resources',
    'organization_calendar_holidays','organization_member_capacities',
    'organization_subscriptions','organization_work_calendars',
    'project_budgets','project_comments','project_decisions',
    'project_deliverables','project_milestones','project_risks_issues',
    'project_task_dependencies','project_tasks','project_time_entries',
    'projects','service_requests'
  ] LOOP
    EXECUTE format('DROP POLICY IF EXISTS zirconai_backend_tenant_access ON public.%I',t);
    EXECUTE format(
      'CREATE POLICY zirconai_backend_tenant_access ON public.%I FOR ALL TO zirconai_backend USING (public.zirconai_backend_can_access_org(organization_id)) WITH CHECK (public.zirconai_backend_can_access_org(organization_id))',
      t
    );
  END LOOP;
END $$;

DROP POLICY IF EXISTS zirconai_backend_read_org ON public.organizations;
CREATE POLICY zirconai_backend_read_org ON public.organizations
FOR SELECT TO zirconai_backend USING (public.zirconai_backend_can_access_org(id));
DROP POLICY IF EXISTS zirconai_backend_insert_org ON public.organizations;
CREATE POLICY zirconai_backend_insert_org ON public.organizations
FOR INSERT TO zirconai_backend WITH CHECK (public.zirconai_backend_is_pilot());
DROP POLICY IF EXISTS zirconai_backend_update_org ON public.organizations;
CREATE POLICY zirconai_backend_update_org ON public.organizations
FOR UPDATE TO zirconai_backend USING (public.zirconai_backend_is_pilot())
WITH CHECK (public.zirconai_backend_is_pilot());
DROP POLICY IF EXISTS zirconai_backend_delete_org ON public.organizations;
CREATE POLICY zirconai_backend_delete_org ON public.organizations
FOR DELETE TO zirconai_backend USING (public.zirconai_backend_is_pilot());

DROP POLICY IF EXISTS zirconai_backend_read_memberships ON public.organization_memberships;
CREATE POLICY zirconai_backend_read_memberships ON public.organization_memberships
FOR SELECT TO zirconai_backend
USING (user_id = auth.uid() OR public.zirconai_backend_is_pilot());
DROP POLICY IF EXISTS zirconai_backend_manage_memberships ON public.organization_memberships;
CREATE POLICY zirconai_backend_manage_memberships ON public.organization_memberships
FOR ALL TO zirconai_backend USING (public.zirconai_backend_is_pilot())
WITH CHECK (public.zirconai_backend_is_pilot());

DROP POLICY IF EXISTS zirconai_backend_read_self_pilot ON public.platform_pilots;
CREATE POLICY zirconai_backend_read_self_pilot ON public.platform_pilots
FOR SELECT TO zirconai_backend USING (user_id = auth.uid());

DROP POLICY IF EXISTS zirconai_backend_read_plans ON public.subscription_plans;
CREATE POLICY zirconai_backend_read_plans ON public.subscription_plans
FOR SELECT TO zirconai_backend USING (is_active = true OR public.zirconai_backend_is_pilot());
DROP POLICY IF EXISTS zirconai_backend_manage_plans ON public.subscription_plans;
CREATE POLICY zirconai_backend_manage_plans ON public.subscription_plans
FOR ALL TO zirconai_backend USING (public.zirconai_backend_is_pilot())
WITH CHECK (public.zirconai_backend_is_pilot());

DROP POLICY IF EXISTS zirconai_backend_notifications_owner ON public.user_notifications;
CREATE POLICY zirconai_backend_notifications_owner ON public.user_notifications
FOR ALL TO zirconai_backend
USING (user_id = auth.uid() AND public.zirconai_backend_can_access_org(organization_id))
WITH CHECK (user_id = auth.uid() AND public.zirconai_backend_can_access_org(organization_id));

DROP POLICY IF EXISTS zirconai_backend_victor_conversations_owner ON public.victor_conversations;
CREATE POLICY zirconai_backend_victor_conversations_owner ON public.victor_conversations
FOR ALL TO zirconai_backend
USING (user_id = auth.uid() AND public.zirconai_backend_can_access_org(organization_id))
WITH CHECK (user_id = auth.uid() AND public.zirconai_backend_can_access_org(organization_id));

DROP POLICY IF EXISTS zirconai_backend_victor_messages_owner ON public.victor_messages;
CREATE POLICY zirconai_backend_victor_messages_owner ON public.victor_messages
FOR ALL TO zirconai_backend
USING (EXISTS (
  SELECT 1 FROM public.victor_conversations c
  WHERE c.id = conversation_id AND c.user_id = auth.uid()
    AND public.zirconai_backend_can_access_org(c.organization_id)
))
WITH CHECK (EXISTS (
  SELECT 1 FROM public.victor_conversations c
  WHERE c.id = conversation_id AND c.user_id = auth.uid()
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
      AND m.user_id = auth.uid() AND m.role IN ('owner','pilot','admin')
  )
);

DROP POLICY IF EXISTS zirconai_backend_read_deliverable_objects ON storage.objects;
CREATE POLICY zirconai_backend_read_deliverable_objects ON storage.objects
FOR SELECT TO zirconai_backend
USING (
  bucket_id = 'client-deliverables'
  AND array_length(storage.foldername(name),1) = 2
  AND public.zirconai_backend_can_access_org(split_part(name,'/',1)::uuid)
);
