# ChabiLelo — Phase 1 & Incremental Build Map

## Phase 1 (This Scaffold)
- [x] Monorepo folder layout (`backend/` + `frontend/` + `.vscode/`)
- [x] Core SQLAlchemy 2.0 data model covering all 28 entities from `notes.md`
- [x] `PlatformConfig` table for Open Decisions `D01`–`D18` (zero hard-coded unresolved policies)
- [x] Server-side RBAC + hotel-level scoping + `require_active_member` 20% verification gate
- [x] Eligibility (40 rooms / <=5 hotels) & Finance (20% net excl. GST) service stubs
- [x] 3-portal React + Vite + Tailwind frontend shell (`/admin`, `/hotel`, `/member`) with neutral pre-activation lock screen

## Next Phases
- **Phase 2**: Hotel Onboarding, KYC Document Uploads (Cloudflare R2 signed URLs), Affidavit & Admin Approval Queue
- **Phase 3**: Hotel-Originated Membership Sales, 20% Remittance Matching & Individual Member Activation
- **Phase 4**: Multi-Category Destination Discovery, Filters & Hotel Room Inventory Calendar
- **Phase 5**: Booking Workflow, Peak-Date Disclosures, Stay Records & Exchange Imbalance Ledger
- **Phase 6**: Mandatory Initial Sales Training, Notifications & Support Escalation
