-- Per-member daily delivery capacity for resource planning.
create table if not exists public.organization_member_capacities (
 id uuid primary key default gen_random_uuid(),
 organization_id uuid not null,
 user_id uuid not null,
 daily_capacity_hours numeric(5,2) not null default 8 check (daily_capacity_hours>0 and daily_capacity_hours<=24),
 effective_from date not null default current_date,
 effective_to date,
 notes text not null default '' check (char_length(notes)<=500),
 created_at timestamptz not null default now(),
 updated_at timestamptz not null default now(),
 constraint member_capacity_membership_fk foreign key(organization_id,user_id)
   references public.organization_memberships(organization_id,user_id) on delete cascade,
 constraint member_capacity_dates_check check (effective_to is null or effective_to>=effective_from),
 unique(organization_id,user_id)
);
create index if not exists idx_member_capacities_user_org on public.organization_member_capacities(user_id,organization_id);
alter table public.organization_member_capacities enable row level security;
drop policy if exists members_read_member_capacities on public.organization_member_capacities;
create policy members_read_member_capacities on public.organization_member_capacities for select to authenticated using (
 exists (select 1 from public.organization_memberships m join public.organizations o on o.id=m.organization_id and o.status='active'
 where m.organization_id=organization_member_capacities.organization_id and m.user_id=(select auth.uid()))
);
revoke all on public.organization_member_capacities from anon,authenticated;
grant select on public.organization_member_capacities to authenticated;
