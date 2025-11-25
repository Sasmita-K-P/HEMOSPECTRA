// create or update profile (upsert)
import { supabase } from './services/supabase';

export async function upsertProfile(userId: string, profile: { username?: string, full_name?: string, avatar_url?: string }) {
  const { data, error } = await supabase
    .from('profiles')
    .upsert({ id: userId, ...profile }, { onConflict: 'id' })
    .select();

  if (error) throw error;
  return data;
}

export async function getProfile(userId: string) {
  const { data, error } = await supabase
    .from('profiles')
    .select('*')
    .eq('id', userId)
    .single();

  if (error && error.code !== 'PGRST116') throw error; // PGRST116 = no rows? handle as needed
  return data;
}

export async function saveResult(userId: string | null, result: {
  hb_estimate: number,
  hb_ci_lower: number,
  hb_ci_upper: number,
  anemia_class: string,
  confidence: number,
  tone_group: number,
  quality_flags: object,
  explanations: object,
  image_url?: string
}) {
  const row = {
    user_id: userId,
    hb_estimate: result.hb_estimate,
    hb_ci_lower: result.hb_ci_lower,
    hb_ci_upper: result.hb_ci_upper,
    anemia_class: result.anemia_class,
    confidence: result.confidence,
    tone_group: result.tone_group,
    quality_flags: result.quality_flags,
    explanations: result.explanations,
    image_url: result.image_url
  };

  const { data, error } = await supabase.from('results').insert(row).select();
  if (error) throw error;
  return data;
}