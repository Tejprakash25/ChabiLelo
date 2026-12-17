# ChabiLelo (by Goodlad Twinstars) — Phase 1 Scaffold

Centralized, hotel-owned holiday membership exchange platform.

## Architecture Overview
- **Backend (`backend/`)**: FastAPI + Pydantic + SQLAlchemy 2.0 + Alembic + PostgreSQL (Neon/Supabase cloud DB recommended on Windows 10 i3-2120; no Docker required).
- **Frontend (`frontend/`)**: React + Vite + TypeScript + Tailwind CSS with 3 isolated portal routes (`/admin`, `/hotel`, `/member`).
- **Core Business Gates Built Into Phase 1**:
  - `PlatformConfig` table storing all 18 configurable open decisions (`D01`–`D18`).
  - Strict eligibility rules: minimum **40 guest rooms** per property & maximum **5 hotels** per owner/group.
  - Compulsory **20% per-member platform revenue share** (GST extra) with a **server-side activation gate** (`require_active_member`) blocking directory, search, availability, and booking APIs until individually verified.
  - Separate, linked ledgers (`Membership`, `MemberPayment`, `PlatformShare`, `ExchangeLedger`, `AuditLog`) with zero hotel-to-hotel accommodation settlement.

## Quick Start on Windows 10 (PowerShell / Git Bash)

### 1. Backend
```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# Edit .env with your Neon/Supabase PostgreSQL DATABASE_URL (or keep local SQLite URL for quick smoke test)
uvicorn app.main:app --reload --port 8000
```
API docs: `http://localhost:8000/docs`

### 2. Seed Default Categories & Open-Decision Config
```powershell
python -m scripts.seed_defaults
```

### 3. Frontend
```powershell
cd frontend
copy .env.example .env
npm install
npm run dev
```
App URL: `http://localhost:5173`

> **Windows 10 Speed Tip**: Add this project folder to Windows Defender exclusions so `node_modules` and `.venv` run fast on your i3-2120.
