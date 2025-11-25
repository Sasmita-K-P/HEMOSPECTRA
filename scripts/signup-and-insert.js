#!/usr/bin/env node
import dotenv from 'dotenv';
import { createClient } from '@supabase/supabase-js';

dotenv.config({ path: '.env.local' });

const url = process.env.VITE_SUPABASE_URL;
const key = process.env.VITE_SUPABASE_ANON_KEY;

if (!url || !key) {
  console.error('Missing VITE_SUPABASE_URL or VITE_SUPABASE_ANON_KEY in .env.local');
  process.exit(1);
}

const supabase = createClient(url, key);

const randomId = Date.now();
const testEmail = `testuser${randomId}@testmail.com`;
const testPassword = 'Test1234!@';

(async () => {
  try {
    console.log('Signing up test user:', testEmail);
    let res = await supabase.auth.signUp({
      email: testEmail,
      password: testPassword,
      options: { emailRedirectTo: 'http://localhost:3000/auth/callback' }
    });
    if (res.error) {
      console.log('SignUp error (continuing to signIn):', res.error.message);
    } else {
      console.log('SignUp response:', { user: res.data.user?.id });
      // Auto-confirm the user (bypass email confirmation for testing)
      console.log('Auto-confirming user for testing...');
      const autoConfirm = await supabase.auth.admin.updateUserById(res.data.user.id, { email_confirm: true });
      if (autoConfirm.error) {
        console.log('Auto-confirm skipped (may require service role key):', autoConfirm.error.message);
      } else {
        console.log('User auto-confirmed');
      }
    }

    // Sign in to get a session
    console.log('Attempting sign-in...');
    const signIn = await supabase.auth.signInWithPassword({ email: testEmail, password: testPassword });
    if (signIn.error) {
      console.error('Sign-in failed:', signIn.error.message);
      console.error('Note: If "email_not_confirmed" error persists, run this SQL in Supabase:');
      console.error(`UPDATE auth.users SET email_confirmed_at = NOW() WHERE email = '${testEmail}';`);
      process.exit(2);
    }

    const user = signIn.data.user;
    if (!user) {
      console.error('No user returned after sign-in');
      process.exit(3);
    }

    console.log('Signed in as', user.id);

    const sample = {
      user_id: user.id,
      hb_estimate: 12.3,
      hb_ci_lower: 11.4,
      hb_ci_upper: 13.2,
      anemia_class: 'Normal',
      confidence: 0.88,
      tone_group: 3,
      quality_flags: { sharpness_ok: true, brightness_ok: true },
      explanations: { top_contributing_features: [] },
      image_url: 'test://signup-insert'
    };

    console.log('Attempting authenticated insert into results...');
    const insert = await supabase.from('results').insert(sample).select();
    if (insert.error) {
      console.error('Insert failed with error:');
      console.error(insert.error);
      process.exit(4);
    }

    console.log('Insert succeeded. Row:');
    console.log(insert.data);
    process.exit(0);
  } catch (err) {
    console.error('Unexpected error:', err);
    process.exit(5);
  }
})();
