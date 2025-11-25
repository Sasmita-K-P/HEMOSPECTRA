#!/usr/bin/env node
import dotenv from 'dotenv';
import { createClient } from '@supabase/supabase-js';

dotenv.config({ path: '.env.local' });

const url = process.env.VITE_SUPABASE_URL;
const key = process.env.VITE_SUPABASE_ANON_KEY;

if (!url || !key) {
  console.error('❌ Missing VITE_SUPABASE_URL or VITE_SUPABASE_ANON_KEY');
  process.exit(1);
}

const supabase = createClient(url, key);

// Fixed test credentials
const TEST_EMAIL = 'testuser@hemoscan.test';
const TEST_PASSWORD = 'Test1234!@';

(async () => {
  try {
    console.log('=== CREATE/SIGNIN TEST ACCOUNT ===\n');

    // Try to sign up
    console.log(`Attempting to create account...`);
    const signUpRes = await supabase.auth.signUp({
      email: TEST_EMAIL,
      password: TEST_PASSWORD,
    });

    if (signUpRes.error) {
      if (signUpRes.error.message.includes('already registered')) {
        console.log('✓ Account already exists (expected)\n');
      } else {
        throw signUpRes.error;
      }
    } else {
      console.log(`✓ Account created with ID: ${signUpRes.data.user?.id}\n`);
    }

    // Sign in
    console.log(`Signing in...`);
    const signInRes = await supabase.auth.signInWithPassword({
      email: TEST_EMAIL,
      password: TEST_PASSWORD,
    });

    if (signInRes.error) {
      throw signInRes.error;
    }

    const user = signInRes.data.user;
    console.log(`✓ Signed in successfully\n`);
    console.log('=== TEST ACCOUNT CREDENTIALS ===');
    console.log(`Email:    ${TEST_EMAIL}`);
    console.log(`Password: ${TEST_PASSWORD}`);
    console.log(`User ID:  ${user.id}\n`);
    console.log('Use these credentials to sign in to the app or Supabase.');
    process.exit(0);
  } catch (err) {
    console.error('❌ Error:', err.message);
    process.exit(1);
  }
})();
