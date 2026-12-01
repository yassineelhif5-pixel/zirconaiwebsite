-- Tenant-scoped in-app notifications for client portal events.
create table if not exists public.user_notifications (
 id uuid primary key default gen_random_uuid(),
 organization_id uuid not null,
 user_id uuid not null,
 event_type text not null check (event_type in ('project_comment','service_request_created','deliverable_submitted','deliverable_reviewed')),
 title text not null check (char_length(btrim(title)) between 1 and 200),
 body text not null default '' check (char_length(body)<=1000),
 resource_type text not null check (resource_type in ('project','service_request','deliverable')),
 resource_id uuid,
 read_at timestamptz,
 created_at timestamptz not null default now(),
 constraint user_notifications_membership_fk foreign key(organization_id,user_id)
   references public.organization_memberships(organization_id,user_id) on delete cascade
);
create index if not exists idx_user_notifications_unread on public.user_notifications(user_id,organization_id,read_at,created_at desc);
create index if not exists idx_user_notifications_org_created on public.user_notifications(organization_id,created_at desc);
alter table public.user_notifications enable row level security;
drop policy if exists users_read_own_notifications on public.user_notifications;
create policy users_read_own_notifications on public.user_notifications for select to authenticated using (
 user_id=(select auth.uid()) and exists (
  select 1 from public.organization_memberships m join public.organizations o on o.id=m.organization_id and o.status='active'
  where m.organization_id=user_notifications.organization_id and m.user_id=(select auth.uid())
 )
);
revoke all on public.user_notifications from anon,authenticated;
grant select on public.user_notifications to authenticated;
