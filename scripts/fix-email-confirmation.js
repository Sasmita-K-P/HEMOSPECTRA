#!/usr/bin/env node
import dotenv from 'dotenv';
import { createClient } from '@supabase/supabase-js';
import { execSync } from 'child_process';

dotenv.config({ path: '.env.local' });

const url = process.env.VITE_SUPABASE_URL;
const key = process.env.VITE_SUPABASE_ANON_KEY;
const projectRef = url.match(/https:\/\/([a-zA-Z0-9-]+)\.supabase\.co/)?.[1];

if (!url || !key) {
    console.error('Missing VITE_SUPABASE_URL or VITE_SUPABASE_ANON_KEY in .env.local');
    process.exit(1);
}

console.log('=== SUPABASE EMAIL CONFIRMATION FIX ===');
console.log('');
console.log('Email confirmation is preventing signin. To fix this, you have 2 options:');
console.log('');
console.log('OPTION 1 (FASTEST - Recommended for testing):');
console.log('  Go to: https://app.supabase.com/project/' + projectRef + '/settings/auth');
console.log('  Find: "Email Provider" section');
console.log('  Disable: Toggle OFF "Confirm email"');
console.log('  Then: Run this script again');
console.log('');
console.log('OPTION 2 (Alternative):');
console.log('  In Supabase SQL Editor, run:');
console.log('  UPDATE auth.users SET email_confirmed_at = NOW() WHERE email_confirmed_at IS NULL;');
console.log('  Then: Run this script again');
console.log('');
console.log('After applying one of these fixes, execute:');
console.log('  node ./scripts/signup-and-insert.js');
console.log('');
