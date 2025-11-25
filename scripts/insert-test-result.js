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

(async () => {
  try {
    const sample = {
      user_id: null,
      hb_estimate: 12.3,
      hb_ci_lower: 11.4,
      hb_ci_upper: 13.2,
      anemia_class: 'Normal',
      confidence: 0.88,
      tone_group: 3,
      quality_flags: { sharpness_ok: true, brightness_ok: true },
      explanations: { top_contributing_features: [] },
      image_url: 'test://local'
    };

    console.log('Attempting to insert test row into `results`...');
    const res = await supabase.from('results').insert(sample).select();

    if (res.error) {
      console.error('Insert failed with error:');
      console.error(res.error);
      process.exit(2);
    }

    console.log('Insert succeeded. Returned row:');
    console.log(res.data);
    process.exit(0);
  } catch (err) {
    console.error('Unexpected error:');
    console.error(err);
    process.exit(3);
  }
})();
