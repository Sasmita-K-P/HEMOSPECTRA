-- Create a simple health-check table that the connectivity script can query.
-- Idempotent - safe to run multiple times.

create table if not exists public.__health_check (
  id serial primary key,
  created_at timestamptz default now()
);

insert into public.__health_check (created_at) values (now()) on conflict do nothing;
