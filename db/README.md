# Database setup (Supabase)

This folder contains SQL you can run in Supabase to create helper tables used by the app.

Files:
- `create_profiles_table.sql` — creates a `profiles` table linked to `auth.users`, adds an `updated_at` trigger and a `user_profiles` view.

How to apply:
1. Open your Supabase project → `SQL` → `New query`.
2. Copy the contents of `db/create_profiles_table.sql` into the SQL editor.
3. Run the query. You must be logged in as a project owner.

Notes:
- This approach is safe and manual — the SQL runs in your Supabase project and does not require storing service-role keys locally.
- If you prefer automated migrations, consider using the Supabase CLI and adding this SQL as a migration.
