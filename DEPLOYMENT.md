# BuildProof deployment (Vercel + Render)

## Before deploying

- Push the contents of this `BuildProof` folder to a GitHub repository.
- Keep `backend/.env` out of Git. Set `GEMINI_API_KEY` as a secret in Render instead.
- This is a controlled interview demo, not a production release gate.

## 1. Deploy the API on Render

1. In Render, choose **New > Blueprint** and connect the GitHub repository containing this folder.
2. If the repository root is this `BuildProof` folder, Render will detect `render.yaml`.
3. Create the service. In its Environment settings, set `GEMINI_API_KEY` to your Gemini key.
4. Wait for the service to become Live. Copy its service URL, for example `https://buildproof-api.onrender.com`.
5. Test `https://YOUR-RENDER-SERVICE.onrender.com/health`; it should return JSON with `"status":"ok"`.

If Render cannot detect the Blueprint because the repository has an enclosing folder, set the Blueprint path to `BuildProof/render.yaml`, or make `BuildProof` the repository root.

## 2. Deploy the frontend on Vercel

1. In Vercel, choose **Add New > Project** and import the same GitHub repository.
2. Set **Root Directory** to `frontend`.
3. Framework preset: **Vite**. Build command: `npm run build`. Output directory: `dist`.
4. Add environment variable `VITE_API_BASE_URL` with the Render API URL, with no trailing slash. Example: `https://buildproof-api.onrender.com`.
5. Deploy and copy the Vercel domain, e.g. `https://buildproof-demo.vercel.app`.

## 3. Allow the Vercel origin in Render

1. Return to the Render API service's Environment settings.
2. Set `FRONTEND_ORIGINS` to the exact Vercel origin, e.g. `https://buildproof-demo.vercel.app` (no path, no trailing slash).
3. Save changes and wait for Render to redeploy.
4. If you use a Vercel preview domain, add each required origin as a comma-separated value. Prefer the stable production domain.

## 4. Verify the public demo

1. Open the Vercel URL in a private/incognito browser window.
2. Run the prefilled sample requirements.
3. Expected controlled-fixture behavior: the IDOR and manager self-approval checks fail; supported threshold checks pass; unsupported scenarios remain explicitly unsupported.
4. Confirm the browser does not show a CORS or network error.

## Security boundaries

- The intentionally vulnerable target app router is deliberately **not mounted on the public FastAPI application**. The executor imports it into a private in-process ASGI app for controlled tests only.
- The frontend contains no Gemini API key. The key is stored only in Render environment variables.
- Identity in the fixture is simulated. Do not connect real users, real expense data, or production systems.
- This MVP does not include user authentication, durable multi-tenant storage, distributed rate limiting, or production-grade abuse protection. Share it as a controlled demo and rotate the Gemini key if it is ever exposed.
- Render free services may sleep when idle; the first request after inactivity can take longer.

## Local development

For local use, the frontend can omit `VITE_API_BASE_URL`; Vite's dev proxy will route `/api` to `http://127.0.0.1:8000`.
