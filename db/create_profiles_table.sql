-- Create a `profiles` table linked to Supabase Auth (recommended pattern)
-- Run this SQL in the Supabase Dashboard → SQL Editor.
-- This table stores user profile metadata and links to the built-in `auth.users` table.

-- Enable uuid extension if not enabled (Supabase usually provides this):
-- create extension if not exists "pgcrypto";

-- Create a `profiles` table linked to Supabase Auth (recommended pattern)
-- Run this SQL in the Supabase Dashboard → SQL Editor.
-- This file is now idempotent: it creates the table if missing, then ensures columns/index exist,
-- creates/updates the trigger function, and (re)creates the view.

-- Create table if it does not exist (minimal definition)
create table if not exists public.profiles (
  id uuid not null primary key references auth.users(id) on delete cascade
);

-- Ensure columns exist (safe to run repeatedly)
alter table public.profiles
  add column if not exists username text;

alter table public.profiles
  add column if not exists full_name text;

alter table public.profiles
  add column if not exists avatar_url text;

alter table public.profiles
  add column if not exists created_at timestamptz default now();

alter table public.profiles
  add column if not exists updated_at timestamptz default now();

-- Add registration-related fields if not present
alter table public.profiles
  add column if not exists age integer;

alter table public.profiles
  add column if not exists gender text;

alter table public.profiles
  add column if not exists terms_accepted boolean default false;

-- Create a unique index for username if desired (allows multiple NULLs)
create unique index if not exists idx_profiles_username on public.profiles(username);

-- Trigger function to keep updated_at fresh
create or replace function public.set_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

drop trigger if exists profiles_updated_at on public.profiles;
create trigger profiles_updated_at
  before update on public.profiles
  for each row execute function public.set_updated_at();

-- Optional: a simple view combining auth.users and profiles
create or replace view public.user_profiles as
select
  u.id,
  u.email,
  u.confirmed_at,
  p.username,
  p.full_name,
  p.avatar_url,
  p.age,
  p.gender,
  p.terms_accepted,
  p.created_at,
  p.updated_at
from auth.users u
left join public.profiles p on p.id = u.id;

-- Grants: allow anon (client) to read profiles via RLS if you set up policies.
-- For now, do not expose admin privileges to anon.
