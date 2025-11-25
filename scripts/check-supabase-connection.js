#!/usr/bin/env node
import dotenv from 'dotenv';
import { createClient } from '@supabase/supabase-js';

// Prefer `.env.local` when present (matches Vite dev convention)
dotenv.config({ path: '.env.local' });

const url = process.env.VITE_SUPABASE_URL;
const key = process.env.VITE_SUPABASE_ANON_KEY;

if (!url || !key) {
  console.error('Missing environment variables. Copy `.env.example` to `.env.local` and fill values.');
  process.exit(1);
}

const supabase = createClient(url, key);

(async () => {
  try {
    // Query a likely-missing table — if the service is reachable, we'll get a response object (error or data).
    // This helps distinguish network/connectivity problems from an empty DB.
    const { data, error, status } = await supabase.from('__health_check').select('*').limit(1);

    if (error) {
      console.error('Supabase responded with an error object:');
      console.error(error);
      console.log(`HTTP status: ${status}`);
      process.exit(2);
    }

    console.log('Supabase is reachable. Query result (may be empty):');
    console.log(data);
    process.exit(0);
  } catch (err) {
    console.error('Network or client error when contacting Supabase:');
    console.error(err);
    process.exit(3);
  }
})();
