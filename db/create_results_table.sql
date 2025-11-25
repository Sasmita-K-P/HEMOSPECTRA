-- Create a `results` table to store analysis results from the app.
-- Idempotent: safe to run repeatedly.

-- Ensure pgcrypto (for gen_random_uuid) is available. Supabase usually provides it.
create extension if not exists pgcrypto;

create table if not exists public.results (
  id uuid default gen_random_uuid() primary key,
  user_id uuid references auth.users(id) on delete set null,
  created_at timestamptz default now(),
  hb_estimate numeric(4,1),
  hb_ci_lower numeric(4,1),
  hb_ci_upper numeric(4,1),
  anemia_class text,
  confidence numeric(3,2),
  tone_group integer,
  quality_flags jsonb,
  explanations jsonb,
  image_url text
);

-- Add missing columns safely if table exists with different schema
alter table public.results add column if not exists user_id uuid references auth.users(id) on delete set null;
alter table public.results add column if not exists created_at timestamptz default now();
alter table public.results add column if not exists hb_estimate numeric(4,1);
alter table public.results add column if not exists hb_ci_lower numeric(4,1);
alter table public.results add column if not exists hb_ci_upper numeric(4,1);
alter table public.results add column if not exists anemia_class text;
alter table public.results add column if not exists confidence numeric(3,2);
alter table public.results add column if not exists tone_group integer;
alter table public.results add column if not exists quality_flags jsonb;
alter table public.results add column if not exists explanations jsonb;
alter table public.results add column if not exists image_url text;

create index if not exists idx_results_user_id on public.results(user_id);
create index if not exists idx_results_created_at on public.results(created_at);

-- Optional: simple view of recent results
create or replace view public.recent_results as
select * from public.results order by created_at desc limit 100;
