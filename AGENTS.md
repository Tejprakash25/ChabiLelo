# AGENTS.md — ChabiLelo

Lean engineering instructions for coding agents working in `ChabiLelo` (Goodlad Twinstars). Follow Ponytail: solve the full problem with the smallest complete change, zero extra jargon, zero unrequested abstractions.

## 1. Repo & Stack
- **Backend (`backend/`):** Python 3.13+, FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2, SQLite (local dev) / PostgreSQL (staging/prod).
- **Frontend (`frontend/`):** React, TypeScript, Vite 4, Tailwind CSS.
- **Branches:** `dev` (active work), `main` (deployment). Do not create extra branches or commit unless asked.

## 2. Hard Environment Rules (Do Not Break)
- **Passwords:** Use direct `bcrypt` in `backend/app/core/security.py` (72-byte safe). Never add `passlib`.
- **Tests:** Run `pytest` from `backend/` (uses `backend/pytest.ini` so `app` imports cleanly on Windows).
- **Frontend build:** Local dev runs older Node.js with Vite 4 (`vite@4.5.5`). Do not upgrade Vite or edit `frontend/package.json` unless explicitly requested.
- **API calls:** Local frontend proxies `/api` and `/health` to `http://127.0.0.1:8000` via `frontend/vite.config.ts`. Never hardcode `http://localhost:8000` in frontend code (breaks IPv4/CORS on Windows).

## 3. Non-Negotiable Product Gates
Never weaken, bypass, or hard-code around these rules:
- **Hotel eligibility:** Minimum 40 guest rooms per property; maximum 5 hotels per owner/group (checked by group + PAN).
- **Private KYC:** Uploaded hotel documents stay private and role-gated. Never serve them from a public static folder.
- **20% share & GST:** Platform share is 20% of net membership fee excluding GST, plus applicable GST. Reject partial share verification.
- **Member unlock gate:** Hotel admission never activates exchange access. Unverified or suspended members must get `403` on directory, search, availability, and booking endpoints, with only a neutral status message in UI.
- **Dynamic rules:** Store tunable commercial rules in `PlatformConfig`, not magic constants.

## 4. Coding Workflow (Ponytail)
1. **Map before editing:** Read affected callers, schemas, models, tests, and config before touching any file.
2. **Smallest complete change:** Implement only what was asked. Reuse existing helpers, services, and patterns. Do not add dependencies for small tasks.
3. **Fix root causes once:** For bugs, grep every caller and fix the shared source rather than patching symptoms.
4. **Known shortcuts:** Mark any temporary shortcut with a one-line comment: `shortcut: <limit>, <when to upgrade>`.
5. **UI copy & styling:** Use plain everyday English in the UI (no internal jargon like "pre-activation", "dossier", "remittance", or "entitlement"). Use `:root` CSS tokens (60-30-10 color ratio), `1px` borders, `tabular-nums` on money/numbers, and no raw Tailwind palette classes in markup.

## 5. Security & File Safety
- Check every change for broken access control, role bypass, path traversal on uploads, injection, and leaked secrets.
- Never weaken auth, CORS, input validation, or exception handling to make a test pass.
- Never commit `.env`, `*.db`, credentials, or private uploads.
- Preserve unrelated local changes. Never run `git reset`, `git checkout --`, `git clean`, or delete files without explicit approval.

## 6. Verification & Response Format
- Update or add focused tests for any new or changed behavior.
- Run:
  - Backend: `pytest` (from `backend/`)
  - Frontend: `npm run build` (from `frontend/`)
  - Repo: `git diff --check`
- If a check cannot run in your environment, say so plainly—never claim it passed.
- **Response closing:** Lead with what changed, list touched files and checks run, and end with 1–2 lines stating what was skipped and any remaining risk.
