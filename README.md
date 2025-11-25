<div align="center">
<img width="1200" height="475" alt="GHBanner" src="https://github.com/user-attachments/assets/0aa67016-6eaf-458a-adb2-6e31a0763ed6" />
</div>

# Run and deploy your AI Studio app

This contains everything you need to run your app locally.

View your app in AI Studio: https://ai.studio/apps/temp/1

## Run Locally

**Prerequisites:**  Node.js


1. Install dependencies:
   `npm install`
2. Set the `VITE_GEMINI_API_KEY` (or `API_KEY` for server-only) in [.env.local](.env.local) to your Gemini/Google AI key
3. Run the app:
   `npm run dev`

## Environment / Supabase setup

- **Create env file**: Copy `.env.example` to `.env.local` at the project root and fill the values.

- **Required values**:
   - `VITE_SUPABASE_URL` : your Supabase project URL (e.g. `https://xxxxx.supabase.co`)
   - `VITE_SUPABASE_ANON_KEY` : your Supabase anon/public key

- **Start/Restart**: After creating or updating `.env.local`, restart the dev server (`npm run dev`). Vite only picks up env changes on restart.

## Connecting the DB

- The project uses `services/supabase.ts` which reads `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY` from Vite envs and creates a client with `@supabase/supabase-js`.
- To get Supabase credentials:
   1. Go to your Supabase dashboard
   2. Open Project Settings → API
   3. Copy the `Project URL` and the `anon` key under `API keys`

If you prefer environment variable names without the `VITE_` prefix for server code, add them to a separate server-side env (not committed) and adapt the code accordingly.
