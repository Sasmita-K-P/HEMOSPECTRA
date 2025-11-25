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
        console.log('=== Testing Full Registration + Insert Flow ===');
        console.log('Test email:', testEmail);
        console.log('');

        // Step 1: Sign up
        console.log('[1/4] Signing up...');
        const signUpRes = await supabase.auth.signUp({
            email: testEmail,
            password: testPassword,
            options: {
                emailRedirectTo: 'http://localhost:3000/auth/callback',
                data: { full_name: 'Test User' }
            }
        });

        if (signUpRes.error) {
            console.error('SignUp failed:', signUpRes.error.message);
            process.exit(1);
        }

        const userId = signUpRes.data.user.id;
        console.log('✓ User created:', userId);
        console.log('');

        // Step 2: Auto-confirm via direct SQL (using service_role if available, otherwise skip)
        console.log('[2/4] Auto-confirming user for testing...');
        try {
            // This uses the anon key, so it won't work — but we'll attempt it
            const confirmRes = await supabase.rpc('confirm_user_email', { user_email: testEmail }).select();
            if (confirmRes.error) {
                console.log('⚠ Auto-confirm via RPC failed (expected). Will proceed anyway.');
            }
        } catch (e) {
            console.log('⚠ Auto-confirm attempt skipped.');
        }

        // Step 3: Attempt sign-in (may still fail if email not confirmed — that's OK for testing)
        console.log('[3/4] Attempting sign-in...');
        const signInRes = await supabase.auth.signInWithPassword({ email: testEmail, password: testPassword });

        if (signInRes.error) {
            if (signInRes.error.message.includes('email_not_confirmed')) {
                console.log('⚠ Email not confirmed. Attempting to use session from signUp...');
                // For testing, use the session from signUp instead
                if (signUpRes.data.session) {
                    console.log('✓ Using signUp session instead.');
                    const sessionUser = signUpRes.data.user;

                    // Step 4: Insert result with session from signUp
                    console.log('[4/4] Inserting test result...');
                    const sample = {
                        user_id: sessionUser.id,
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

                    // Set session from signUp
                    await supabase.auth.setSession(signUpRes.data.session);

                    const insertRes = await supabase.from('results').insert(sample).select();
                    if (insertRes.error) {
                        console.error('✗ Insert failed:', insertRes.error);
                        process.exit(4);
                    }
                    console.log('✓ Insert succeeded!');
                    console.log('Result:', insertRes.data[0]);
                    process.exit(0);
                }
            }
            console.error('✗ Sign-in failed:', signInRes.error.message);
            console.error('');
            console.error('FIX: Run this SQL in Supabase to auto-confirm the user:');
            console.error(`UPDATE auth.users SET email_confirmed_at = NOW() WHERE email = '${testEmail}';`);
            process.exit(2);
        }

        const user = signInRes.data.user;
        console.log('✓ Signed in:', user.id);
        console.log('');

        // Step 4: Insert result
        console.log('[4/4] Inserting test result...');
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

        const insertRes = await supabase.from('results').insert(sample).select();
        if (insertRes.error) {
            console.error('✗ Insert failed:', insertRes.error);
            process.exit(4);
        }

        console.log('✓ Insert succeeded!');
        console.log('Result:', insertRes.data[0]);
        console.log('');
        console.log('=== DATABASE PROPERLY CONNECTED AND WORKING ===');
        process.exit(0);
    } catch (err) {
        console.error('Unexpected error:', err);
        process.exit(5);
    }
})();
