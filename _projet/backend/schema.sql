-- ZirconAI — schéma de référence pour la plateforme d'agents et de Skills (PostgreSQL / Supabase).
-- Couvre : registre d'agents, Skills, fournisseurs et modèles, routage, sessions, comptage des tokens,
-- coûts, politiques budgétaires, permissions, outils, journal d'audit, approbations humaines.
-- À appliquer dans un projet dédié, avec Row Level Security activée (voir fin de fichier).

create table tenants (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  created_at timestamptz not null default now()
);

create table model_providers (
  id text primary key,                    -- 'openai', 'anthropic', 'mistral', 'local-gpu-01'…
  kind text not null check (kind in ('cloud','local','private')),
  approved_for_sensitive boolean not null default false
);

create table models (
  id text primary key,                    -- identifiant interne
  provider_id text not null references model_providers(id),
  provider_model text not null,           -- nom chez le fournisseur
  input_cost_per_mtok numeric(12,4) not null,
  output_cost_per_mtok numeric(12,4) not null,
  context_window int not null,
  active boolean not null default true
);

create table agents (
  id text primary key,                    -- 'victor', 'nathalie'…
  name text not null,
  role text not null,
  system_prompt text not null,
  default_model_id text references models(id),
  status text not null default 'soon' check (status in ('available','busy','offline','soon')),
  version int not null default 1,
  updated_at timestamptz not null default now()
);

create table skills (
  id text primary key,                    -- 'token-optimizer'…
  name text not null,
  category text not null,
  status text not null check (status in ('integrated','available','demo')),
  version text not null,
  definition jsonb not null               -- instructions, workflows, outils requis
);

create table agent_skills (
  agent_id text references agents(id) on delete cascade,
  skill_id text references skills(id) on delete cascade,
  primary key (agent_id, skill_id)
);

create table tools (
  id text primary key,
  description text not null,
  risk_level text not null check (risk_level in ('read','write','sensitive'))
);

create table agent_tool_permissions (
  agent_id text references agents(id) on delete cascade,
  tool_id text references tools(id) on delete cascade,
  requires_approval boolean not null default false,  -- true pour toute action 'sensitive'
  primary key (agent_id, tool_id)
);

create table routing_rules (
  id bigserial primary key,
  tenant_id uuid references tenants(id),
  priority int not null,
  condition jsonb not null,               -- ex. {"sensitivity":"high"} ou {"complexity":"low"}
  target_model_id text not null references models(id),
  fallback_model_id text references models(id)
);

create table budget_policies (
  id bigserial primary key,
  tenant_id uuid not null references tenants(id),
  scope text not null check (scope in ('tenant','project','department','agent','model')),
  scope_ref text,
  period text not null check (period in ('day','month')),
  limit_eur numeric(12,2) not null,
  alert_threshold numeric(4,3) not null default 0.85
);

create table sessions (
  id uuid primary key default gen_random_uuid(),
  tenant_id uuid references tenants(id),
  user_ref text,
  entry_agent_id text references agents(id),
  created_at timestamptz not null default now()
);

create table messages (
  id bigserial primary key,
  session_id uuid not null references sessions(id) on delete cascade,
  agent_id text references agents(id),
  role text not null check (role in ('user','assistant','tool','system')),
  content text not null,
  created_at timestamptz not null default now()
);

create table usage_events (
  id bigserial primary key,
  tenant_id uuid references tenants(id),
  session_id uuid references sessions(id),
  agent_id text references agents(id),
  model_id text references models(id),
  project_ref text,
  department_ref text,
  input_tokens int not null,
  output_tokens int not null,
  cost_eur numeric(12,6) not null,
  latency_ms int,
  status text not null default 'ok',
  created_at timestamptz not null default now()
);
create index on usage_events (tenant_id, created_at);

create table approvals (
  id bigserial primary key,
  session_id uuid references sessions(id),
  agent_id text references agents(id),
  tool_id text references tools(id),
  request jsonb not null,
  status text not null default 'pending' check (status in ('pending','approved','rejected')),
  decided_by text,
  decided_at timestamptz
);

create table audit_logs (
  id bigserial primary key,
  tenant_id uuid references tenants(id),
  actor text not null,                    -- agent ou utilisateur
  action text not null,
  target text,
  details jsonb,
  created_at timestamptz not null default now()
);

-- Vue de consommation pour le tableau de bord AI Cost Intelligence
create view cost_by_month as
select tenant_id, date_trunc('month', created_at) as month, agent_id, model_id, project_ref,
       sum(input_tokens + output_tokens) as tokens, sum(cost_eur) as cost_eur
from usage_events group by 1,2,3,4,5;

-- Isolation des clients (tenants) : activer RLS et filtrer sur le tenant de l'utilisateur authentifié.
alter table sessions enable row level security;
alter table messages enable row level security;
alter table usage_events enable row level security;
alter table budget_policies enable row level security;
alter table audit_logs enable row level security;
alter table approvals enable row level security;
-- Exemple de politique (Supabase) : le JWT porte la revendication tenant_id.
create policy tenant_isolation on usage_events
  using (tenant_id = (auth.jwt() ->> 'tenant_id')::uuid);
