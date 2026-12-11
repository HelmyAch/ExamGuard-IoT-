-- ExamGuard : a executer une fois dans Supabase > SQL Editor
create table if not exists public.alerts (
  id bigint generated always as identity primary key,
  device_id text not null,
  object_name text not null,
  confidence real not null,
  location text,
  photo text,
  detected_at timestamp not null,
  created_at timestamptz not null default now()
);

-- Acces reserve a la cle secrete (aucune politique publique)
alter table public.alerts enable row level security;
grant select, insert on public.alerts to service_role;

-- Dossier prive pour les photos
insert into storage.buckets (id, name, public)
values ('captures', 'captures', false)
on conflict (id) do nothing;
