#!/usr/bin/env node
import dotenv from 'dotenv';
import { createClient } from '@supabase/supabase-js';

dotenv.config({ path: '.env.local' });

const table = process.argv[2] || 'results';
const url = process.env.VITE_SUPABASE_URL;
const key = process.env.VITE_SUPABASE_ANON_KEY;

if (!url || !key) {
  console.error('Missing VITE_SUPABASE_URL or VITE_SUPABASE_ANON_KEY in .env.local');
  process.exit(1);
}

const supabase = createClient(url, key);

(async () => {
  try {
    console.log(`Checking table: ${table}`);
    const { data, error, status } = await supabase.from(table).select('*').limit(1);

    if (error) {
      console.error('Supabase returned an error:');
      console.error(error);
      console.log(`HTTP status: ${status}`);
      if (error.code === 'PGRST205') {
        console.log('Table does not exist. Run the SQL migration in `db/` to create required tables.');
      }
      process.exit(2);
    }

    console.log(`Table exists. Sample row (may be empty):`);
    console.log(data);

    // Try a harmless insert if table is `__health_check` or `results` (skip if results has strict constraints)
    if (table === '__health_check') {
      const ins = await supabase.from('__health_check').insert({}).select();
      if (ins.error) {
        console.error('Insert failed:', ins.error);
        process.exit(3);
      }
      console.log('Inserted health-check row:', ins.data);
    }

    process.exit(0);
  } catch (err) {
    console.error('Network/client error contacting Supabase:');
    console.error(err);
    process.exit(3);
  }
})();
