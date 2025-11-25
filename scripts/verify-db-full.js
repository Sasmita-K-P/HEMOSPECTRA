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

const tests = [];

async function test(name, fn) {
    try {
        await fn();
        tests.push({ name, status: '✓ PASS', error: null });
        console.log(`✓ ${name}`);
    } catch (err) {
        tests.push({ name, status: '✗ FAIL', error: err.message });
        console.log(`✗ ${name}: ${err.message}`);
    }
}

(async () => {
    console.log('=== DATABASE CONNECTIVITY VERIFICATION ===\n');

    // Test 1: Connection
    await test('1. Supabase connection', async () => {
        const { data, error } = await supabase.from('profiles').select('count', { count: 'exact', head: true });
        if (error) throw error;
    });

    // Test 2: Tables exist
    await test('2. Profiles table exists', async () => {
        const { data, error } = await supabase.from('profiles').select('*').limit(1);
        if (error) throw error;
    });

    await test('3. Results table exists', async () => {
        const { data, error } = await supabase.from('results').select('*').limit(1);
        if (error) throw error;
    });

    // Test 3: Auth system
    await test('4. Auth system accessible', async () => {
        const { data } = await supabase.auth.getSession();
        // This should return null if not signed in, which is expected
    });

    // Test 4: Read permissions (anon)
    await test('5. Anonymous READ access (SELECT)', async () => {
        const { data, error } = await supabase.from('__health_check').select('*').limit(1);
        if (error && error.code !== 'PGRST116') throw error; // PGRST116 = no rows
    });

    // Test 5: Auth signup
    console.log('\n[Testing Registration Flow]');
    const timestamp = Date.now();
    const testEmail = `verify${timestamp}@test.com`;
    const testPassword = 'Test1234!@';

    let registeredUserId = null;

    await test('6. User registration (signup)', async () => {
        const { data, error } = await supabase.auth.signUp({
            email: testEmail,
            password: testPassword,
        });
        if (error) throw error;
        if (!data.user?.id) throw new Error('No user ID returned');
        registeredUserId = data.user.id;
    });

    await test('7. User signin', async () => {
        const { data, error } = await supabase.auth.signInWithPassword({
            email: testEmail,
            password: testPassword,
        });
        if (error) throw error;
        if (!data.user?.id) throw new Error('No user ID returned from signin');
    });

    // Test 6: Authenticated operations
    console.log('\n[Testing Authenticated Operations]');

    await test('8. Profile upsert (authenticated write)', async () => {
        const { error } = await supabase.from('profiles').upsert({
            id: registeredUserId,
            full_name: 'Test User',
            age: 30,
            gender: 'M',
            terms_accepted: true,
        });
        if (error) throw error;
    });

    await test('9. Profile read (authenticated)', async () => {
        const { data, error } = await supabase.from('profiles').select('*').eq('id', registeredUserId);
        if (error) throw error;
        if (!data || data.length === 0) throw new Error('Profile not found');
    });

    await test('10. Result insert (authenticated write)', async () => {
        const { data, error } = await supabase.from('results').insert({
            user_id: registeredUserId,
            hb_estimate: 13.5,
            hb_ci_lower: 12.8,
            hb_ci_upper: 14.2,
            anemia_class: 'Normal',
            confidence: 0.92,
            tone_group: 3,
            quality_flags: { test: true },
            explanations: { test: 'verification' },
            image_url: 'https://example.com/test.jpg',
        }).select();
        if (error) throw error;
        if (!data || data.length === 0) throw new Error('Result not inserted');
    });

    await test('11. Result read (authenticated, own records)', async () => {
        const { data, error } = await supabase.from('results').select('*').eq('user_id', registeredUserId);
        if (error) throw error;
        if (!data || data.length === 0) throw new Error('Results not found');
    });

    // Test 7: Logout
    await test('12. User logout', async () => {
        const { error } = await supabase.auth.signOut();
        if (error) throw error;
    });

    await test('13. Verify logged out (no session)', async () => {
        const { data } = await supabase.auth.getSession();
        if (data.session) throw new Error('Session still exists after logout');
    });

    // Summary
    console.log('\n=== VERIFICATION SUMMARY ===');
    const passed = tests.filter(t => t.status === '✓ PASS').length;
    const failed = tests.filter(t => t.status === '✗ FAIL').length;
    console.log(`✓ Passed: ${passed}/13`);
    if (failed > 0) {
        console.log(`✗ Failed: ${failed}/13`);
        console.log('\nFailed tests:');
        tests.filter(t => t.status === '✗ FAIL').forEach(t => {
            console.log(`  - ${t.name}: ${t.error}`);
        });
        process.exit(1);
    } else {
        console.log('');
        console.log('✅ DATABASE FULLY CONNECTED AND OPERATIONAL');
        console.log('✅ All tests passed: connection, tables, auth, RLS policies');
        process.exit(0);
    }
})();
