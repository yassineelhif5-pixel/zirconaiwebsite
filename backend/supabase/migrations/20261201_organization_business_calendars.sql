-- Organization business calendars and non-working holidays.
create table if not exists public.organization_work_calendars (
 id uuid primary key default gen_random_uuid(),
 organization_id uuid not null unique references public.organizations(id) on delete cascade,
 name text not null default 'Calendrier standard',
 timezone text not null default 'Europe/Paris',
 workdays smallint[] not null default array[1,2,3,4,5]::smallint[],
 created_at timestamptz not null default now(),
 updated_at timestamptz not null default now(),
 constraint organization_calendar_name_length check (char_length(btrim(name)) between 1 and 120),
 constraint organization_calendar_timezone_length check (char_length(timezone) between 1 and 80),
 constraint organization_calendar_workdays_count check (cardinality(workdays) between 1 and 7),
 constraint organization_calendar_workdays_values check (workdays <@ array[1,2,3,4,5,6,7]::smallint[])
);
create unique index if not exists idx_org_calendar_id_org on public.organization_work_calendars(id,organization_id);
create table if not exists public.organization_calendar_holidays (
 id uuid primary key default gen_random_uuid(),
 calendar_id uuid not null,
 organization_id uuid not null,
 holiday_date date not null,
 name text not null check (char_length(btrim(name)) between 1 and 160),
 created_at timestamptz not null default now(),
 constraint organization_calendar_holiday_calendar_fk foreign key(calendar_id,organization_id)
   references public.organization_work_calendars(id,organization_id) on delete cascade,
 unique(calendar_id,holiday_date)
);
create index if not exists idx_org_calendar_holidays_date on public.organization_calendar_holidays(organization_id,holiday_date);
alter table public.organization_work_calendars enable row level security;
alter table public.organization_calendar_holidays enable row level security;
drop policy if exists members_read_organization_work_calendars on public.organization_work_calendars;
create policy members_read_organization_work_calendars on public.organization_work_calendars for select to authenticated using (
 exists (select 1 from public.organization_memberships m join public.organizations o on o.id=m.organization_id and o.status='active'
 where m.organization_id=organization_work_calendars.organization_id and m.user_id=(select auth.uid()))
);
drop policy if exists members_read_organization_calendar_holidays on public.organization_calendar_holidays;
create policy members_read_organization_calendar_holidays on public.organization_calendar_holidays for select to authenticated using (
 exists (select 1 from public.organization_memberships m join public.organizations o on o.id=m.organization_id and o.status='active'
 where m.organization_id=organization_calendar_holidays.organization_id and m.user_id=(select auth.uid()))
);
revoke all on public.organization_work_calendars,public.organization_calendar_holidays from anon,authenticated;
grant select on public.organization_work_calendars,public.organization_calendar_holidays to authenticated;
