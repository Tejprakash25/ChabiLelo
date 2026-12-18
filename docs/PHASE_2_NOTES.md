# ChabiLelo — Phase 2: Hotel Onboarding, KYC Uploads & Admin Approval

## Mandatory KYC Document Types (`document_type`)
Every applicant hotel must upload and have **VERIFIED** by an admin/compliance reviewer before approval:
1. `ownership_proof` — Ownership deed / sale deed / registered lease agreement
2. `business_constitution` — Proprietorship proof / Partnership deed / LLP / COI + MOA + AOA
3. `pan_card` — Entity or proprietor PAN card
4. `authorized_signatory_id` — Signatory identity + board resolution / authorization letter
5. `signed_affidavit` — Executed affidavit-cum-declaration

Optional / property-dependent uploads also supported: `gst_certificate`, `fire_noc`, `fssai_licence`, `municipal_permit`, `tourism_licence`, `other`.

## Non-Negotiable Approval Gates Enforced Server-Side
- Property has at least **40 guest rooms** (`PlatformConfig.min_property_rooms`)
- Owner/group has at most **5 hotels** (`PlatformConfig.max_hotels_per_group`, checked against both declared count and existing PAN-linked hotels)
- `affidavit_accepted == True`
- All 5 mandatory KYC documents uploaded, `VERIFIED`, and not expired
- At least 1 sales-training nominee (`TrainingRecord`) registered

## Seeded Dev Accounts (`python -m scripts.seed_defaults`)
- **Platform Admin:** `admin@chabilelo.in` / `Admin@123`
- **Demo Hotel Admin (Lonavala, 45 rooms):** `hotel@chabilelo.in` / `Hotel@123`
- **Demo Unverified Member:** `member@chabilelo.in` / `Member@123`
