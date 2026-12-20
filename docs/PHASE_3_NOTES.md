# ChabiLelo — Phase 3: Membership Sales, 20% Share & Member Unlock

## Core Commercial & Security Rules
- Only **APPROVED** hotels can sell memberships (`POST /api/v1/hotels/me/memberships`).
- Every membership carries a compulsory **20% platform share** calculated on net membership fee **excluding GST** (GST is tracked and charged extra).
- Every newly created membership starts locked (`MemberAccess.exchange_active = False`).
- Hotels can submit their 20% payment reference (`POST /api/v1/hotels/me/shares/{share_id}/submit-payment`), which marks the payment pending review but **never** activates member access.
- Platform Admin / Finance verifies the exact full amount (`share_due_excl_gst + gst_due`) via `PATCH /api/v1/admin/shares/{share_id}/verify`. Short/partial payments return `422` and keep access locked.
- Verified payment unlocks **only that individual member** (`MemberAccess.exchange_active = True`).
- Inactive or suspended members receive `403` on `/api/v1/member/discover/categories` and `/api/v1/member/discover/hotels`.
