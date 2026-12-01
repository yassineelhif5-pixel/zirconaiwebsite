-- Client portal comments and Victor AI conversation storage.
create table if not exists public.project_comments (
  id uuid primary key default gen_random_uuid(),
  organization_id uuid not null references public.organizations(id) on delete cascade,
  project_id uuid not null references public.projects(id) on delete cascade,
  author_id uuid not null references auth.users(id) on delete restrict,
  body text not null check (char_length(btrim(body)) between 1 and 5000),
  visibility text not null default 'client' check (visibility in ('client','internal')),
  created_at timestamptz not null default now()
);
create index if not exists idx_project_comments_org_project_created on public.project_comments(organization_id,project_id,created_at desc);
alter table public.project_comments enable row level security;
drop policy if exists members_read_project_comments on public.project_comments;
create policy members_read_project_comments on public.project_comments for select to authenticated using (
 exists (select 1 from public.organization_memberships m where m.organization_id=project_comments.organization_id and m.user_id=auth.uid())
);
create table if not exists public.victor_conversations (
 id uuid primary key default gen_random_uuid(),
 organization_id uuid not null references public.organizations(id) on delete cascade,
 user_id uuid not null references auth.users(id) on delete cascade,
 project_id uuid references public.projects(id) on delete set null,
 title text not null default 'Nouvelle conversation',
 created_at timestamptz not null default now(),
 updated_at timestamptz not null default now()
);
create index if not exists idx_victor_conversations_user_org on public.victor_conversations(user_id,organization_id,updated_at desc);
alter table public.victor_conversations enable row level security;
drop policy if exists members_read_victor_conversations on public.victor_conversations;
create policy members_read_victor_conversations on public.victor_conversations for select to authenticated using (
 user_id=auth.uid() and exists (select 1 from public.organization_memberships m where m.organization_id=victor_conversations.organization_id and m.user_id=auth.uid())
);
create table if not exists public.victor_messages (
 id uuid primary key default gen_random_uuid(),
 conversation_id uuid not null references public.victor_conversations(id) on delete cascade,
 role text not null check (role in ('user','assistant')),
 content text not null check (char_length(btrim(content)) between 1 and 20000),
 provider text, model text, tokens_input bigint, tokens_output bigint,
 created_at timestamptz not null default now()
);
create index if not exists idx_victor_messages_conversation_created on public.victor_messages(conversation_id,created_at);
alter table public.victor_messages enable row level security;
drop policy if exists owners_read_victor_messages on public.victor_messages;
create policy owners_read_victor_messages on public.victor_messages for select to authenticated using (
 exists (select 1 from public.victor_conversations c where c.id=victor_messages.conversation_id and c.user_id=auth.uid())
);
revoke all on table public.project_comments,public.victor_conversations,public.victor_messages from anon,authenticated;
grant select on table public.project_comments,public.victor_conversations,public.victor_messages to authenticated;
