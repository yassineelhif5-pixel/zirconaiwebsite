-- Separate read and write policies. Organization members can read their
-- active tenant data, but Pilot alone can modify operational data. Client
-- portal writes are granted only for comments, service requests, deliverables,
-- and the recipient's own notifications.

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
    EXECUTE format('DROP POLICY IF EXISTS zirconai_backend_tenant_read ON public.%I',t);
    EXECUTE format('DROP POLICY IF EXISTS zirconai_backend_pilot_write ON public.%I',t);
    EXECUTE format(
      'CREATE POLICY zirconai_backend_tenant_read ON public.%I FOR SELECT TO zirconai_backend USING (public.zirconai_backend_can_access_org(organization_id))',
      t
    );
    EXECUTE format(
      'CREATE POLICY zirconai_backend_pilot_write ON public.%I FOR ALL TO zirconai_backend USING (public.zirconai_backend_is_pilot()) WITH CHECK (public.zirconai_backend_is_pilot())',
      t
    );
  END LOOP;
END $$;

DROP POLICY IF EXISTS zirconai_backend_client_comment_insert ON public.project_comments;
CREATE POLICY zirconai_backend_client_comment_insert ON public.project_comments
FOR INSERT TO zirconai_backend
WITH CHECK (
  author_id = public.zirconai_backend_user_id()
  AND visibility = 'client'
  AND public.zirconai_backend_can_access_org(organization_id)
  AND EXISTS (SELECT 1 FROM public.projects p
    WHERE p.id = project_comments.project_id
      AND p.organization_id = project_comments.organization_id)
);

DROP POLICY IF EXISTS zirconai_backend_client_service_request_insert ON public.service_requests;
CREATE POLICY zirconai_backend_client_service_request_insert ON public.service_requests
FOR INSERT TO zirconai_backend
WITH CHECK (
  requester_id = public.zirconai_backend_user_id()
  AND status = 'new'
  AND public.zirconai_backend_can_access_org(organization_id)
);

DROP POLICY IF EXISTS zirconai_backend_client_deliverable_insert ON public.project_deliverables;
CREATE POLICY zirconai_backend_client_deliverable_insert ON public.project_deliverables
FOR INSERT TO zirconai_backend
WITH CHECK (
  status = 'in_review'
  AND approved_by IS NULL
  AND approved_at IS NULL
  AND storage_path IS NOT NULL
  AND split_part(storage_path,'/',1) = organization_id::text
  AND split_part(storage_path,'/',2) = project_id::text
  AND public.zirconai_backend_can_access_org(organization_id)
  AND EXISTS (SELECT 1 FROM public.projects p
    WHERE p.id = project_deliverables.project_id
      AND p.organization_id = project_deliverables.organization_id)
);

DROP POLICY IF EXISTS zirconai_backend_client_deliverable_update ON public.project_deliverables;
CREATE POLICY zirconai_backend_client_deliverable_update ON public.project_deliverables
FOR UPDATE TO zirconai_backend
USING (
  public.zirconai_backend_is_pilot()
  OR EXISTS (SELECT 1 FROM public.organization_memberships m
    WHERE m.organization_id = project_deliverables.organization_id
      AND m.user_id = public.zirconai_backend_user_id()
      AND m.role IN ('owner','admin','client_admin','project_manager'))
)
WITH CHECK (
  public.zirconai_backend_is_pilot()
  OR EXISTS (SELECT 1 FROM public.organization_memberships m
    WHERE m.organization_id = project_deliverables.organization_id
      AND m.user_id = public.zirconai_backend_user_id()
      AND m.role IN ('owner','admin','client_admin','project_manager'))
);
