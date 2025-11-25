-- RLS policies for profiles, results and optional health_check
-- Run these in Supabase SQL editor (Project owner)

-- 1) Profiles: allow authenticated users to manage their own profile
alter table if exists public.profiles enable row level security;

create policy if not exists profiles_is_owner_all on public.profiles
  for all
  using ( auth.uid() = id )
  with check ( auth.uid() = id );

-- 2) Results: allow authenticated users to insert/select their own results
alter table if exists public.results enable row level security;

create policy if not exists results_insert_authenticated on public.results
  for insert
  with check ( auth.role() = 'authenticated' and (auth.uid() = user_id or user_id is null) );

create policy if not exists results_select_owner on public.results
  for select
  using ( auth.role() = 'authenticated' and auth.uid() = user_id );

create policy if not exists results_update_owner on public.results
  for update
  using ( auth.role() = 'authenticated' and auth.uid() = user_id )
  with check ( auth.role() = 'authenticated' and auth.uid() = user_id );

-- 3) Optional: health_check (for connectivity script). Only enable temporarily for testing.
alter table if exists public.__health_check enable row level security;

create policy if not exists healthcheck_allow_anon_insert on public.__health_check
  for insert
  using ( auth.role() = 'anon' );

-- Notes:
-- - These policies assume clients use Supabase client's auth session (authenticated) so auth.uid() resolves.
-- - After applying, test registration and insertion flows from your app.
-- - Remove or tighten the `healthcheck_allow_anon_insert` policy after testing.
