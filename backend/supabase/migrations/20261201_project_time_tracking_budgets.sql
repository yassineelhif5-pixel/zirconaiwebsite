-- Time tracking and project budget controls.
create unique index if not exists idx_projects_id_organization on public.projects(id,organization_id);

create table if not exists public.project_time_entries (
 id uuid primary key default gen_random_uuid(),
 organization_id uuid not null,
 project_id uuid not null,
 task_id uuid,
 user_id uuid not null references auth.users(id) on delete restrict,
 entry_date date not null default current_date,
 hours numeric(7,2) not null check (hours>0 and hours<=24),
 description text not null default '' check (char_length(description)<=2000),
 billable boolean not null default true,
 hourly_rate numeric(10,2) check (hourly_rate is null or hourly_rate>=0),
 cost_amount numeric(14,2) generated always as (case when hourly_rate is null then null else round(hours*hourly_rate,2) end) stored,
 created_at timestamptz not null default now(),
 updated_at timestamptz not null default now(),
 constraint project_time_entries_project_org_fk foreign key(project_id,organization_id)
   references public.projects(id,organization_id) on delete cascade,
 constraint project_time_entries_task_project_fk foreign key(task_id,project_id)
   references public.project_tasks(id,project_id) on delete cascade
);
create index if not exists idx_time_entries_project_date on public.project_time_entries(project_id,entry_date desc);
create index if not exists idx_time_entries_user_date on public.project_time_entries(user_id,entry_date desc);
create index if not exists idx_time_entries_org on public.project_time_entries(organization_id,project_id);

create table if not exists public.project_budgets (
 id uuid primary key default gen_random_uuid(),
 organization_id uuid not null,
 project_id uuid not null unique,
 planned_amount numeric(14,2) not null check (planned_amount>=0),
 currency text not null default 'EUR' check (currency='EUR'),
 notes text not null default '' check (char_length(notes)<=2000),
 updated_by uuid references auth.users(id) on delete set null,
 created_at timestamptz not null default now(),
 updated_at timestamptz not null default now(),
 constraint project_budgets_project_org_fk foreign key(project_id,organization_id)
   references public.projects(id,organization_id) on delete cascade
);
create index if not exists idx_project_budgets_org on public.project_budgets(organization_id);

create or replace function public.refresh_project_actual_hours()
returns trigger language plpgsql security invoker
set search_path = pg_catalog, public, pg_temp
as $$
declare
 target_task uuid;
begin
 if tg_op in ('UPDATE','DELETE') and old.task_id is not null then
   update public.project_tasks set actual_hours=(
     select sum(te.hours) from public.project_time_entries te where te.task_id=old.task_id
   ),updated_at=now() where id=old.task_id;
 end if;
 if tg_op in ('INSERT','UPDATE') and new.task_id is not null then
   update public.project_tasks set actual_hours=(
     select sum(te.hours) from public.project_time_entries te where te.task_id=new.task_id
   ),updated_at=now() where id=new.task_id;
 end if;
 if tg_op='DELETE' then return old; else return new; end if;
end;
$$;
drop trigger if exists trg_refresh_project_actual_hours on public.project_time_entries;
create trigger trg_refresh_project_actual_hours
 after insert or update or delete on public.project_time_entries
 for each row execute function public.refresh_project_actual_hours();

alter table public.project_time_entries enable row level security;
alter table public.project_budgets enable row level security;
drop policy if exists members_read_project_time_entries on public.project_time_entries;
create policy members_read_project_time_entries on public.project_time_entries for select to authenticated using (
 exists (select 1 from public.organization_memberships m join public.organizations o on o.id=m.organization_id and o.status='active'
 where m.organization_id=project_time_entries.organization_id and m.user_id=(select auth.uid()))
);
drop policy if exists members_read_project_budgets on public.project_budgets;
create policy members_read_project_budgets on public.project_budgets for select to authenticated using (
 exists (select 1 from public.organization_memberships m join public.organizations o on o.id=m.organization_id and o.status='active'
 where m.organization_id=project_budgets.organization_id and m.user_id=(select auth.uid()))
);
revoke all on public.project_time_entries,public.project_budgets from anon,authenticated;
grant select on public.project_time_entries,public.project_budgets to authenticated;
