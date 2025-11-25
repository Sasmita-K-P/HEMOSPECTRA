
import { User, AnalysisResult } from "../types";
import { supabase } from "./supabase";

// Simple storageService backed by Supabase. Requires `profiles` and `results` tables.
export const storageService = {
  // --- Auth / User Management ---
  register: async (email: string, password: string, age: number, gender: 'Male' | 'Female' | 'Other', termsAccepted: boolean): Promise<User> => {
    // Create user with Supabase Auth
    const { data: signData, error: signError } = await supabase.auth.signUp({ email, password });

    if (signError) {
      throw new Error(signError.message);
    }

    const user = signData.user;
    if (!user) throw new Error('Failed to create user.');

    // Upsert profile
    const profile = {
      id: user.id,
      full_name: null,
      username: null,
      avatar_url: null,
      age,
      gender,
      terms_accepted: termsAccepted
    };

    const { error: upsertErr } = await supabase.from('profiles').upsert(profile);
    if (upsertErr) {
      // Auth user was created — but profile upsert failed. Report error but user exists in auth.
      throw new Error('User created but failed to create profile: ' + upsertErr.message);
    }

    // Build and return a minimal User object compatible with app types
    const newUser: User = {
      id: user.id,
      email: user.email || '',
      password: '', // never store plaintext password
      age,
      gender,
      termsAccepted,
      createdAt: Date.now(),
      shareData: false
    } as unknown as User;

    return newUser;
  },

  login: async (email: string, password: string): Promise<User> => {
    const { data, error } = await supabase.auth.signInWithPassword({ email, password });
    if (error) throw new Error(error.message);

    const user = data.user;
    if (!user) throw new Error('Login failed: no user returned');

    // Fetch profile
    const { data: profileData, error: profileErr } = await supabase.from('profiles').select('*').eq('id', user.id).single();
    if (profileErr && profileErr.code !== 'PGRST116') {
      throw new Error(profileErr.message);
    }

    const profile = profileData || {};

    const out: User = {
      id: user.id,
      email: user.email || '',
      password: '',
      age: profile.age || 0,
      gender: profile.gender || 'Other',
      termsAccepted: !!profile.terms_accepted,
      createdAt: Date.now(),
      shareData: false
    } as unknown as User;

    return out;
  },

  logout: async (): Promise<void> => {
    await supabase.auth.signOut();
  },

  getCurrentUser: async (): Promise<User | null> => {
    const { data } = await supabase.auth.getUser();
    if (!data.user) return null;
    const user = data.user;
    const { data: profileData } = await supabase.from('profiles').select('*').eq('id', user.id).single();
    const profile = profileData || {};
    const out: User = {
      id: user.id,
      email: user.email || '',
      password: '',
      age: profile.age || 0,
      gender: profile.gender || 'Other',
      termsAccepted: !!profile.terms_accepted,
      createdAt: Date.now(),
      shareData: false
    } as unknown as User;
    return out;
  },

  updateUser: async (updatedUser: User): Promise<void> => {
    // Update profile fields in Supabase
    const profileUpdate = {
      id: updatedUser.id,
      full_name: (updatedUser as any).full_name || null,
      username: (updatedUser as any).username || null,
      avatar_url: (updatedUser as any).avatar_url || null,
      age: (updatedUser as any).age || null,
      gender: (updatedUser as any).gender || null,
      terms_accepted: !!(updatedUser as any).termsAccepted
    };

    const { error } = await supabase.from('profiles').upsert(profileUpdate);
    if (error) throw new Error(error.message);
  },

  // --- Data / History Management ---
  saveScan: async (userId: string | null, result: AnalysisResult) => {
    const row = {
      user_id: userId,
      hb_estimate: result.hb_estimate_g_dl,
      hb_ci_lower: result.hb_ci_95 ? result.hb_ci_95[0] : null,
      hb_ci_upper: result.hb_ci_95 ? result.hb_ci_95[1] : null,
      anemia_class: result.anemia_class,
      confidence: result.confidence,
      tone_group: result.tone_group,
      quality_flags: result.quality_flags,
      explanations: result.explanations,
      image_url: result.imageUrl
    };

    const { error } = await supabase.from('results').insert(row);
    if (error) throw error;
  },

  getUserHistory: async (userId: string): Promise<AnalysisResult[]> => {
    const { data, error } = await supabase.from('results').select('*').eq('user_id', userId).order('created_at', { ascending: false });
    if (error) throw error;
    
    // Transform database rows to AnalysisResult
    return (data || []).map((row: any) => ({
      id: row.id,
      timestamp: new Date(row.created_at).getTime(),
      hb_estimate_g_dl: row.hb_estimate,
      hb_ci_95: [row.hb_ci_lower, row.hb_ci_upper] as [number, number],
      anemia_class: row.anemia_class,
      confidence: row.confidence,
      tone_group: row.tone_group,
      quality_flags: row.quality_flags || { sharpness_ok: true, brightness_ok: true, glare_detected: false },
      explanations: row.explanations || { top_contributing_features: [] },
      imageUrl: row.image_url || 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgdmlld0JveD0iMCAwIDIwMCAyMDAiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxyZWN0IHdpZHRoPSIyMDAiIGhlaWdodD0iMjAwIiBmaWxsPSIjZjNmNGY2Ii8+Cjwvc3ZnPg=='
    })) as AnalysisResult[];
  }
};
