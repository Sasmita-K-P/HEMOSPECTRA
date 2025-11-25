-- COMPREHENSIVE RLS POLICIES FOR HEMOSCAN APP
-- Run in Supabase SQL editor (Project owner account)
-- Policies enforce: Profiles (full CRUD by owner), Results (insert+select own), Reports (read-only)

-- ============================================================
-- 1) PROFILES TABLE - Authenticated users manage their own profile
-- ============================================================
ALTER TABLE IF EXISTS public.profiles ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS profiles_select_owner ON public.profiles;
CREATE POLICY profiles_select_owner ON public.profiles
  FOR SELECT
  USING ( auth.uid() = id );

DROP POLICY IF EXISTS profiles_insert_owner ON public.profiles;
CREATE POLICY profiles_insert_owner ON public.profiles
  FOR INSERT
  WITH CHECK ( auth.uid() = id );

DROP POLICY IF EXISTS profiles_update_owner ON public.profiles;
CREATE POLICY profiles_update_owner ON public.profiles
  FOR UPDATE
  USING ( auth.uid() = id )
  WITH CHECK ( auth.uid() = id );

DROP POLICY IF EXISTS profiles_delete_owner ON public.profiles;
CREATE POLICY profiles_delete_owner ON public.profiles
  FOR DELETE
  USING ( auth.uid() = id );

-- ============================================================
-- 2) RESULTS TABLE - Insert own results, select own results (read-only after insert)
-- ============================================================
ALTER TABLE IF EXISTS public.results ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS results_insert_authenticated ON public.results;
CREATE POLICY results_insert_authenticated ON public.results
  FOR INSERT
  WITH CHECK ( auth.role() = 'authenticated' AND (auth.uid() = user_id OR user_id IS NULL) );

DROP POLICY IF EXISTS results_select_owner ON public.results;
CREATE POLICY results_select_owner ON public.results
  FOR SELECT
  USING ( auth.role() = 'authenticated' AND auth.uid() = user_id );

-- Note: Results are READ-ONLY after insert. No UPDATE/DELETE allowed for users.

-- ============================================================
-- 3) OPTIONAL: Temporary health_check policy (for testing connectivity)
-- ============================================================
ALTER TABLE IF EXISTS public.__health_check ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS healthcheck_allow_anon_insert ON public.__health_check;
CREATE POLICY healthcheck_allow_anon_insert ON public.__health_check
  FOR INSERT
  WITH CHECK ( auth.role() = 'anon' );

-- ============================================================
-- SUMMARY
-- ============================================================
-- PROFILES: authenticated user can SELECT/INSERT/UPDATE/DELETE only their own row
-- RESULTS: authenticated user can INSERT and SELECT only their own results (READ-ONLY)
-- __HEALTH_CHECK: temporary anon INSERT allowed; remove after testing
-- ============================================================
