-- ZirconAI subscription and entitlement foundation.
create table if not exists public.subscription_plans (
 id uuid primary key default gen_random_uuid(),
 code text not null unique check (code in ('starter','demo','growth','growth_enterprise')),
 name text not null,
 description text not null default '',
 is_active boolean not null default true,
 price_monthly_cents integer check (price_monthly_cents is null or price_monthly_cents>=0),
 currency text not null default 'EUR' check (currency='EUR'),
 features jsonb not null default '{}'::jsonb check (jsonb_typeof(features)='object'),
 limits jsonb not null default '{}'::jsonb check (jsonb_typeof(limits)='object'),
 created_at timestamptz not null default now(),
 updated_at timestamptz not null default now()
);
insert into public.subscription_plans(code,name,description,is_active,features,limits)
values
 ('starter','Starter','Offre de démarrage ZirconAI',true,'{}'::jsonb,'{}'::jsonb),
 ('demo','Demo','Essai gratuit de 3 jours avec un maximum de 3 planificateurs',true,'{}'::jsonb,'{"trial_days":3,"max_schedulers":3}'::jsonb),
 ('growth','Growth','Offre ZirconAI Growth',true,'{}'::jsonb,'{}'::jsonb),
 ('growth_enterprise','Growth Enterprise','Offre entreprise ZirconAI Growth',true,'{}'::jsonb,'{}'::jsonb)
on conflict (code) do update set
 name=excluded.name,description=excluded.description,is_active=true,
 limits=case when subscription_plans.code='demo' then excluded.limits else subscription_plans.limits end,
 updated_at=now();

create table if not exists public.organization_subscriptions (
 id uuid primary key default gen_random_uuid(),
 organization_id uuid not null references public.organizations(id) on delete cascade,
 plan_id uuid not null references public.subscription_plans(id) on delete restrict,
 status text not null default 'active' check (status in ('trialing','active','past_due','canceled','expired')),
 starts_at timestamptz not null default now(),
 trial_ends_at timestamptz,
 current_period_start timestamptz,
 current_period_end timestamptz,
 canceled_at timestamptz,
 billing_provider text not null default 'manual' check (billing_provider in ('manual','stripe')),
 provider_customer_id text,
 provider_subscription_id text,
 created_by uuid references auth.users(id) on delete set null,
 created_at timestamptz not null default now(),
 updated_at timestamptz not null default now(),
 check (trial_ends_at is null or trial_ends_at>=starts_at),
 check (current_period_end is null or current_period_start is null or current_period_end>=current_period_start)
);
create unique index if not exists idx_one_current_subscription_per_org
 on public.organization_subscriptions(organization_id)
 where status in ('trialing','active','past_due');
create index if not exists idx_org_subscriptions_status_end on public.organization_subscriptions(status,current_period_end);
create index if not exists idx_org_subscriptions_org_created on public.organization_subscriptions(organization_id,created_at desc);
alter table public.subscription_plans enable row level security;
alter table public.organization_subscriptions enable row level security;
drop policy if exists authenticated_read_subscription_plans on public.subscription_plans;
create policy authenticated_read_subscription_plans on public.subscription_plans for select to authenticated using (is_active=true);
drop policy if exists members_read_organization_subscriptions on public.organization_subscriptions;
create policy members_read_organization_subscriptions on public.organization_subscriptions for select to authenticated using (
 exists (select 1 from public.organization_memberships m join public.organizations o on o.id=m.organization_id and o.status='active'
 where m.organization_id=organization_subscriptions.organization_id and m.user_id=(select auth.uid()))
);
revoke all on public.subscription_plans,public.organization_subscriptions from anon,authenticated;
grant select on public.subscription_plans,public.organization_subscriptions to authenticated;
