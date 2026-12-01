-- Cover foreign keys for the new SaaS/project tables and optimize RLS auth lookups.
create index if not exists idx_calendar_holidays_calendar_org on public.organization_calendar_holidays(calendar_id,organization_id);
create index if not exists idx_org_subscriptions_plan on public.organization_subscriptions(plan_id);
create index if not exists idx_org_subscriptions_created_by on public.organization_subscriptions(created_by);
create index if not exists idx_project_budgets_project_org on public.project_budgets(project_id,organization_id);
create index if not exists idx_project_budgets_updated_by on public.project_budgets(updated_by);
create index if not exists idx_project_comments_project on public.project_comments(project_id);
create index if not exists idx_project_comments_author on public.project_comments(author_id);
create index if not exists idx_task_dependencies_org on public.project_task_dependencies(organization_id);
create index if not exists idx_task_dependencies_predecessor_project on public.project_task_dependencies(predecessor_task_id,project_id);
create index if not exists idx_task_dependencies_successor_project on public.project_task_dependencies(successor_task_id,project_id);
create index if not exists idx_time_entries_project_org on public.project_time_entries(project_id,organization_id);
create index if not exists idx_time_entries_task_project on public.project_time_entries(task_id,project_id);
create index if not exists idx_victor_conversations_org on public.victor_conversations(organization_id);
create index if not exists idx_victor_conversations_project on public.victor_conversations(project_id);

drop policy if exists members_read_project_comments on public.project_comments;
create policy members_read_project_comments on public.project_comments for select to authenticated using (
 exists (select 1 from public.organization_memberships m
 where m.organization_id=project_comments.organization_id and m.user_id=(select auth.uid()))
);
drop policy if exists members_read_victor_conversations on public.victor_conversations;
create policy members_read_victor_conversations on public.victor_conversations for select to authenticated using (
 user_id=(select auth.uid()) and exists (select 1 from public.organization_memberships m
 where m.organization_id=victor_conversations.organization_id and m.user_id=(select auth.uid()))
);
drop policy if exists owners_read_victor_messages on public.victor_messages;
create policy owners_read_victor_messages on public.victor_messages for select to authenticated using (
 exists (select 1 from public.victor_conversations c
 where c.id=victor_messages.conversation_id and c.user_id=(select auth.uid()))
);
