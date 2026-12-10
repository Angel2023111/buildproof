# BuildProof — Requirement-Grounded AI Application Release Auditor

BuildProof turns natural-language application requirements into atomic requirements and test scenarios, executes a finite allowlist of checks against a controlled local expense application, and produces evidence-backed release assessments.

## What the demo demonstrates

- Gemini-based requirement decomposition and scenario generation.
- Mapping generated scenarios to explicitly supported test templates.
- Positive, negative, authorization, and boundary checks against a local FastAPI target.
- Requirement-to-scenario traceability, HTTP response evidence, unsupported-scenario handling, and release verdicts.
- JSON export and browser print / Save as PDF.

The included target app intentionally contains two flaws so the auditor has findings to detect: an insecure direct object reference (IDOR) on the expense detail endpoint and manager self-approval. This is a controlled test fixture, not a production app.

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for the Vercel + Render deployment walkthrough. The public API does not mount the intentionally vulnerable target-app routes; those remain available only inside the test executor.

## Windows setup

Requirements: Python 3.10+ and Node.js 18+.

### 1. Configure Gemini

In `backend`, copy `.env.example` to `.env` and add your Gemini API key:

```env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_TIMEOUT_SECONDS=45
```

Do not commit or share `.env`. The ZIP intentionally does not contain API credentials.

### 2. Start the backend

Open a PowerShell terminal:

```powershell
cd path\to\BuildProof\backend
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Keep this terminal open. Backend health check: http://127.0.0.1:8000/health

### 3. Start the frontend

Open a second PowerShell terminal:

```powershell
cd path\to\BuildProof\frontend
npm.cmd install
npm.cmd run dev
```

Keep this terminal open and open http://localhost:5173.

If PowerShell blocks `npm`, use `npm.cmd` as shown.

### 4. Run the demo

The sample requirements are prefilled. Click **Run release audit**. The demo fixture is intentionally vulnerable, so a BLOCKED verdict is the expected outcome when the generated scenarios map to the sample templates.

Expected sample behavior:

- Employee own-expense list: PASS.
- Employee reads another employee's expense: FAIL (intentional IDOR).
- Manager views all expenses: PASS.
- Employee attempts approval: PASS (the target denies it).
- Manager approves a pending expense: PASS.
- Manager approves an already-approved expense: PASS (the target rejects the second approval).
- Manager approves own expense: FAIL (intentional self-approval flaw).
- Expense above 50,000: PASS (manager approval is required).
- Expense exactly 50,000: PASS (the rule says **greater than** 50,000).

Gemini may phrase scenarios differently. BuildProof only executes recognized templates; anything it cannot safely map remains **UNSUPPORTED**, never PASS. The exact-threshold interpretation is an explicit assumption and should be confirmed with the product owner.

## Automated tests

From `backend`:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The test suite checks the intentional target-app flaws, expected access controls, threshold boundaries, template mapping, and the complete nine-scenario demo audit. Tests do not require a Gemini API key because they exercise the executor with deterministic fixtures.

## Architecture

```text
React + Vite dashboard
        |
        v
FastAPI /api/verify
        |
        v
Gemini requirement analyzer
        |
        v
Allowlisted scenario-to-template mapper
        |
        v
Controlled local expense app (ASGI in-process)
        |
        v
Evidence + requirement traceability + release verdict
```

Gemini interprets the requirements and proposes test ideas. Python decides whether a scenario matches a supported template, executes that template, evaluates the observed response, and computes the verdict. The LLM does not execute arbitrary code or choose arbitrary URLs.

## Safety and limitations

- Run locally only. Do not deploy or expose the intentionally vulnerable target app to a network.
- Identity is simulated with request headers; there is no real authentication system.
- The test executor uses a finite allowlist. Unsupported scenarios are not executed and do not count as passing.
- A PASS means that a supported template passed against this controlled fixture. It is not proof of production security or full application correctness.
- The Gemini API key is supplied by the user in `backend/.env`; the project does not include credentials.
- This is an interview/demo MVP, not a production release gate.
