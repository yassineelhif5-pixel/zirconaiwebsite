-- Align direct Supabase Data API SELECT policies with active organization
-- membership. Suspended organizations must be inaccessible even if a member
-- still has a membership row.
DO $$
DECLARE item record;
BEGIN
  FOR item IN SELECT * FROM (VALUES
    ('ai_agent_runs','members_read_ai_agent_runs'),
    ('ai_approval_requests','members_read_ai_approval_requests'),
    ('alert_rules','members_read_alert_rules'),
    ('applications','members_read_applications'),
    ('approval_requests','members_read_approval_requests'),
    ('crm_contacts','members_read_crm_contacts'),
    ('crm_opportunities','members_read_crm_opportunities'),
    ('incidents','members_read_incidents'),
    ('maintenance_plans','members_read_maintenance_plans'),
    ('monitoring_events','members_read_monitoring_events'),
    ('monitoring_resources','members_read_monitoring_resources'),
    ('project_comments','members_read_project_comments'),
    ('project_decisions','members_read_project_decisions'),
    ('project_deliverables','members_read_project_deliverables'),
    ('project_milestones','members_read_project_milestones'),
    ('project_task_dependencies','members_read_project_task_dependencies'),
    ('project_tasks','members_read_project_tasks'),
    ('projects','members_read_projects'),
    ('service_requests','members_read_service_requests')
  ) AS p(table_name,policy_name)
  LOOP
    EXECUTE format('DROP POLICY IF EXISTS %I ON public.%I',item.policy_name,item.table_name);
    EXECUTE format(
      'CREATE POLICY %I ON public.%I FOR SELECT TO authenticated USING (
        EXISTS (
          SELECT 1
          FROM public.organization_memberships m
          JOIN public.organizations o ON o.id=m.organization_id
          WHERE m.organization_id = %I.organization_id
            AND m.user_id = (SELECT auth.uid())
            AND o.status = ''active''
        )
      )',
      item.policy_name,item.table_name,item.table_name
    );
  END LOOP;
END $$;

DROP POLICY IF EXISTS members_read_organizations ON public.organizations;
CREATE POLICY members_read_organizations ON public.organizations
FOR SELECT TO authenticated
USING (
  status='active'
  AND EXISTS (
    SELECT 1 FROM public.organization_memberships m
    WHERE m.organization_id=organizations.id
      AND m.user_id=(SELECT auth.uid())
  )
);

DROP POLICY IF EXISTS members_read_audit_logs ON public.audit_logs;
CREATE POLICY members_read_audit_logs ON public.audit_logs
FOR SELECT TO authenticated
USING (
  EXISTS (
    SELECT 1 FROM public.organization_memberships m
    JOIN public.organizations o ON o.id=m.organization_id
    WHERE m.organization_id=audit_logs.organization_id
      AND m.user_id=(SELECT auth.uid())
      AND m.role IN ('owner','pilot','admin')
      AND o.status='active'
  )
);

DROP POLICY IF EXISTS members_read_victor_conversations ON public.victor_conversations;
CREATE POLICY members_read_victor_conversations ON public.victor_conversations
FOR SELECT TO authenticated
USING (
  user_id=(SELECT auth.uid())
  AND EXISTS (
    SELECT 1 FROM public.organization_memberships m
    JOIN public.organizations o ON o.id=m.organization_id
    WHERE m.organization_id=victor_conversations.organization_id
      AND m.user_id=(SELECT auth.uid())
      AND o.status='active'
  )
);

DROP POLICY IF EXISTS owners_read_victor_messages ON public.victor_messages;
CREATE POLICY owners_read_victor_messages ON public.victor_messages
FOR SELECT TO authenticated
USING (
  EXISTS (
    SELECT 1
    FROM public.victor_conversations c
    JOIN public.organization_memberships m
      ON m.organization_id=c.organization_id
    JOIN public.organizations o ON o.id=m.organization_id
    WHERE c.id=victor_messages.conversation_id
      AND c.user_id=(SELECT auth.uid())
      AND m.user_id=(SELECT auth.uid())
      AND o.status='active'
  )
);

DROP POLICY IF EXISTS platform_pilots_read_self ON public.platform_pilots;
CREATE POLICY platform_pilots_read_self ON public.platform_pilots
FOR SELECT TO authenticated
USING (user_id=(SELECT auth.uid()) AND enabled=true);
