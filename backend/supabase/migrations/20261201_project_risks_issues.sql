-- Project risk and issue register.
create table if not exists public.project_risks_issues (
 id uuid primary key default gen_random_uuid(),
 organization_id uuid not null,
 project_id uuid not null,
 item_type text not null check (item_type in ('risk','issue')),
 title text not null check (char_length(btrim(title)) between 1 and 200),
 description text not null default '' check (char_length(description)<=5000),
 probability smallint not null default 3 check (probability between 1 and 5),
 impact smallint not null default 3 check (impact between 1 and 5),
 risk_score smallint generated always as (probability*impact) stored,
 status text not null default 'open' check (status in ('open','in_progress','mitigated','accepted','closed')),
 mitigation_plan text not null default '' check (char_length(mitigation_plan)<=3000),
 owner_id uuid references auth.users(id) on delete set null,
 due_date date,
 created_by uuid references auth.users(id) on delete set null,
 created_at timestamptz not null default now(),
 updated_at timestamptz not null default now(),
 constraint project_risks_issues_project_org_fk foreign key(project_id,organization_id)
   references public.projects(id,organization_id) on delete cascade
);
create index if not exists idx_project_risks_project_status on public.project_risks_issues(project_id,item_type,status);
create index if not exists idx_project_risks_org_status on public.project_risks_issues(organization_id,status);
create index if not exists idx_project_risks_owner on public.project_risks_issues(owner_id);
alter table public.project_risks_issues enable row level security;
drop policy if exists members_read_project_risks_issues on public.project_risks_issues;
create policy members_read_project_risks_issues on public.project_risks_issues for select to authenticated using (
 exists (select 1 from public.organization_memberships m join public.organizations o on o.id=m.organization_id and o.status='active'
 where m.organization_id=project_risks_issues.organization_id and m.user_id=(select auth.uid()))
);
revoke all on public.project_risks_issues from anon,authenticated;
grant select on public.project_risks_issues to authenticated;
