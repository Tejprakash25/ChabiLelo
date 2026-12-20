from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.v1.hotels import build_hotel_dossier
from app.core.database import get_db
from app.core.enums import HotelStatus, MembershipPaymentStatus, UserRole
from app.dependencies.auth import require_roles
from app.models.config import PlatformConfig
from app.models.hotel import Hotel, HotelDocument, HotelGroup, HotelLicence, Property
from app.models.membership import MemberAccess, Membership, PlatformShare
from app.models.user import User
from app.schemas.common import PlatformConfigOut, PlatformConfigUpdate
from app.schemas.hotel import (
    ApprovalReadinessOut,
    HotelDocumentOut,
    HotelDocumentReviewIn,
    HotelDossierOut,
    HotelLicenceOut,
    HotelOut,
    HotelQueueItemOut,
    HotelStatusUpdateIn,
)
from app.schemas.membership import (
    FinanceSummaryOut,
    MembershipSuspendIn,
    PlatformShareQueueItemOut,
    PlatformShareRejectIn,
    PlatformShareVerifyIn,
)
from app.services.audit import record_audit_event
from app.services.eligibility import check_hotel_approval_readiness
from app.services.storage import resolve_private_kyc_path

router = APIRouter()


@router.get("/config", response_model=list[PlatformConfigOut])
def list_platform_configs(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.PLATFORM_ADMIN)),
) -> list[PlatformConfig]:
    return db.query(PlatformConfig).order_by(PlatformConfig.key).all()


@router.patch("/config/{key}", response_model=PlatformConfigOut)
def update_platform_config(
    key: str,
    payload: PlatformConfigUpdate,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_roles(UserRole.PLATFORM_ADMIN)),
) -> PlatformConfig:
    cfg = db.query(PlatformConfig).filter(PlatformConfig.key == key).first()
    if not cfg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Config key not found.")
    cfg.value = payload.value
    cfg.is_finalized = payload.is_finalized
    record_audit_event(db, admin_user.id, "config.updated", "platform_config", cfg.id, payload.model_dump())
    db.commit()
    db.refresh(cfg)
    return cfg


def _serialize_queue(db: Session, hotels: list[Hotel]) -> list[HotelQueueItemOut]:
    items: list[HotelQueueItemOut] = []
    for hotel in hotels:
        group = db.get(HotelGroup, hotel.hotel_group_id)
        prop = db.query(Property).filter(Property.hotel_id == hotel.id).first()
        readiness = check_hotel_approval_readiness(db, hotel)
        items.append(
            HotelQueueItemOut(
                id=hotel.id,
                trading_name=hotel.trading_name,
                legal_entity_name=hotel.legal_entity_name,
                city=prop.city if prop else None,
                state=prop.state if prop else None,
                total_guest_rooms=prop.total_guest_rooms if prop else 0,
                declared_total_hotels=group.declared_total_hotels if group else 0,
                status=hotel.status,
                readiness=ApprovalReadinessOut(**readiness),
            )
        )
    return items


@router.get("/hotels", response_model=list[HotelQueueItemOut])
def list_all_hotels(
    status_filter: HotelStatus | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.PLATFORM_ADMIN, UserRole.COMPLIANCE_REVIEWER)),
) -> list[HotelQueueItemOut]:
    query = db.query(Hotel).order_by(Hotel.created_at.desc())
    if status_filter:
        query = query.filter(Hotel.status == status_filter)
    return _serialize_queue(db, query.all())


@router.get("/hotels/pending", response_model=list[HotelQueueItemOut])
def list_pending_hotels(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.PLATFORM_ADMIN, UserRole.COMPLIANCE_REVIEWER)),
) -> list[HotelQueueItemOut]:
    hotels = (
        db.query(Hotel)
        .filter(Hotel.status.in_([HotelStatus.APPLIED, HotelStatus.UNDER_REVIEW, HotelStatus.CORRECTION_REQUIRED]))
        .order_by(Hotel.created_at.desc())
        .all()
    )
    return _serialize_queue(db, hotels)


@router.get("/hotels/{hotel_id}/dossier", response_model=HotelDossierOut)
def get_hotel_dossier_for_review(
    hotel_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.PLATFORM_ADMIN, UserRole.COMPLIANCE_REVIEWER)),
) -> HotelDossierOut:
    return build_hotel_dossier(db, hotel_id)


@router.get("/hotels/{hotel_id}/documents/{doc_id}/download")
def admin_download_kyc_document(
    hotel_id: str,
    doc_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.PLATFORM_ADMIN, UserRole.COMPLIANCE_REVIEWER)),
) -> FileResponse:
    doc = db.get(HotelDocument, doc_id)
    if not doc or doc.hotel_id != hotel_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    file_path = resolve_private_kyc_path(doc.storage_key)
    return FileResponse(path=str(file_path), filename=file_path.name)


@router.patch("/documents/{doc_id}/review", response_model=HotelDocumentOut)
def review_kyc_document(
    doc_id: str,
    payload: HotelDocumentReviewIn,
    db: Session = Depends(get_db),
    reviewer: User = Depends(require_roles(UserRole.PLATFORM_ADMIN, UserRole.COMPLIANCE_REVIEWER)),
) -> HotelDocument:
    doc = db.get(HotelDocument, doc_id)
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    doc.verification_status = payload.verification_status
    doc.reviewer_notes = payload.reviewer_notes
    doc.verified_by_user_id = reviewer.id
    doc.verified_at = datetime.now(timezone.utc)

    record_audit_event(
        db,
        reviewer.id,
        "document.reviewed",
        "hotel_document",
        doc.id,
        {"status": payload.verification_status.value, "notes": payload.reviewer_notes},
    )
    db.commit()
    db.refresh(doc)
    return doc


@router.patch("/hotels/{hotel_id}/status", response_model=HotelOut)
def update_hotel_status(
    hotel_id: str,
    payload: HotelStatusUpdateIn,
    db: Session = Depends(get_db),
    reviewer: User = Depends(require_roles(UserRole.PLATFORM_ADMIN, UserRole.COMPLIANCE_REVIEWER)),
) -> Hotel:
    hotel = db.get(Hotel, hotel_id)
    if not hotel:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hotel not found.")

    if payload.status == HotelStatus.APPROVED:
        readiness = check_hotel_approval_readiness(db, hotel)
        if not readiness["is_ready"]:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={
                    "message": "Hotel cannot be approved until all mandatory eligibility & KYC checks pass.",
                    "missing_items": readiness["missing_items"],
                },
            )

    previous_status = hotel.status
    hotel.status = payload.status

    prop = db.query(Property).filter(Property.hotel_id == hotel.id).first()
    if prop:
        prop.is_listed = payload.status == HotelStatus.APPROVED

    action_name = "hotel.approved" if payload.status == HotelStatus.APPROVED else "hotel.status_changed"
    record_audit_event(
        db,
        reviewer.id,
        action_name,
        "hotel",
        hotel.id,
        {"from": previous_status.value, "to": payload.status.value, "notes": payload.notes},
    )
    db.commit()
    db.refresh(hotel)
    return hotel


@router.get("/licences/expiring", response_model=list[HotelLicenceOut])
def list_expiring_licences(
    days: int = Query(default=30, ge=1, le=365),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.PLATFORM_ADMIN, UserRole.COMPLIANCE_REVIEWER)),
) -> list[HotelLicence]:
    cutoff = date.today() + timedelta(days=days)
    return (
        db.query(HotelLicence)
        .filter(HotelLicence.expiry_date.isnot(None), HotelLicence.expiry_date <= cutoff)
        .order_by(HotelLicence.expiry_date)
        .all()
    )


# --- Phase 3: 20% Platform Share Verification, Finance Summary & Member Access Control ---


def _serialize_share_item(db: Session, share: PlatformShare) -> PlatformShareQueueItemOut:
    membership = db.get(Membership, share.membership_id)
    hotel = db.get(Hotel, share.originating_hotel_id)
    member = db.get(User, membership.member_user_id)
    access = db.query(MemberAccess).filter(MemberAccess.membership_id == membership.id).first()
    return PlatformShareQueueItemOut(
        share_id=share.id,
        membership_id=membership.id,
        membership_code=membership.membership_code,
        hotel_id=hotel.id,
        hotel_name=hotel.trading_name,
        member_name=member.full_name,
        member_email=member.email,
        net_consideration_excl_gst=membership.net_consideration_excl_gst,
        share_due_excl_gst=share.share_due_excl_gst,
        gst_due=share.gst_due,
        total_due_incl_gst=share.share_due_excl_gst + share.gst_due,
        amount_received=share.amount_received,
        remittance_reference=share.remittance_reference,
        payment_status=membership.payment_status,
        is_verified=share.is_verified,
        verified_at=share.verified_at,
        exchange_active=bool(access and access.exchange_active),
    )


@router.get("/finance/summary", response_model=FinanceSummaryOut)
def get_finance_summary(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.PLATFORM_ADMIN, UserRole.FINANCE_REVIEWER)),
) -> FinanceSummaryOut:
    shares = db.query(PlatformShare).all()
    active_count = db.query(MemberAccess).filter(MemberAccess.exchange_active.is_(True)).count()
    total_count = len(shares)
    due_excl = sum((s.share_due_excl_gst for s in shares), Decimal("0.00"))
    due_gst = sum((s.gst_due for s in shares), Decimal("0.00"))
    received = sum((s.amount_received for s in shares), Decimal("0.00"))
    outstanding = max((due_excl + due_gst) - received, Decimal("0.00"))

    return FinanceSummaryOut(
        total_memberships=total_count,
        active_members=active_count,
        pending_members=max(total_count - active_count, 0),
        total_share_due_excl_gst=due_excl,
        total_share_gst_due=due_gst,
        total_received=received,
        total_outstanding=outstanding,
    )


@router.get("/shares", response_model=list[PlatformShareQueueItemOut])
def list_platform_shares(
    verified: bool | None = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.PLATFORM_ADMIN, UserRole.FINANCE_REVIEWER)),
) -> list[PlatformShareQueueItemOut]:
    query = db.query(PlatformShare).order_by(PlatformShare.created_at.desc())
    if verified is not None:
        query = query.filter(PlatformShare.is_verified.is_(verified))
    return [_serialize_share_item(db, s) for s in query.all()]


@router.patch("/shares/{share_id}/verify", response_model=PlatformShareQueueItemOut)
def verify_platform_share(
    share_id: str,
    payload: PlatformShareVerifyIn,
    db: Session = Depends(get_db),
    reviewer: User = Depends(require_roles(UserRole.PLATFORM_ADMIN, UserRole.FINANCE_REVIEWER)),
) -> PlatformShareQueueItemOut:
    """
    Non-negotiable individual activation gate (notes.md Section 5.3):
    Full verified 20% share + GST must be received before MemberAccess.exchange_active becomes True.
    """
    share = db.get(PlatformShare, share_id)
    if not share:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment record not found.")

    expected_total = share.share_due_excl_gst + share.gst_due
    if payload.amount_received < expected_total:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                f"Partial payment cannot activate member access. "
                f"Expected at least {expected_total} (20% share {share.share_due_excl_gst} + GST {share.gst_due}), "
                f"received {payload.amount_received}."
            ),
        )

    membership = db.get(Membership, share.membership_id)
    access = db.query(MemberAccess).filter(MemberAccess.membership_id == membership.id).first()
    now = datetime.now(timezone.utc)

    share.amount_received = payload.amount_received
    share.remittance_reference = payload.remittance_reference.strip()
    share.is_verified = True
    share.verified_by_user_id = reviewer.id
    share.verified_at = now

    membership.payment_status = MembershipPaymentStatus.VERIFIED_ACTIVE
    if access:
        access.exchange_active = True
        access.activated_at = now
        access.suspension_reason = None

    record_audit_event(
        db,
        reviewer.id,
        "platform_share.verified",
        "platform_share",
        share.id,
        {"membership_id": membership.id, "amount_received": str(payload.amount_received)},
    )
    record_audit_event(
        db,
        reviewer.id,
        "member_access.activated",
        "member_access",
        access.id if access else membership.id,
        {"membership_code": membership.membership_code},
    )
    db.commit()
    db.refresh(share)
    return _serialize_share_item(db, share)


@router.patch("/shares/{share_id}/reject", response_model=PlatformShareQueueItemOut)
def reject_platform_share(
    share_id: str,
    payload: PlatformShareRejectIn,
    db: Session = Depends(get_db),
    reviewer: User = Depends(require_roles(UserRole.PLATFORM_ADMIN, UserRole.FINANCE_REVIEWER)),
) -> PlatformShareQueueItemOut:
    share = db.get(PlatformShare, share_id)
    if not share:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment record not found.")

    membership = db.get(Membership, share.membership_id)
    access = db.query(MemberAccess).filter(MemberAccess.membership_id == membership.id).first()

    share.is_verified = False
    membership.payment_status = MembershipPaymentStatus.REJECTED_MISMATCH
    if access:
        access.exchange_active = False

    record_audit_event(
        db,
        reviewer.id,
        "platform_share.rejected",
        "platform_share",
        share.id,
        {"reason": payload.reason},
    )
    db.commit()
    db.refresh(share)
    return _serialize_share_item(db, share)


@router.patch("/memberships/{membership_id}/suspend", response_model=PlatformShareQueueItemOut)
def suspend_or_refund_membership(
    membership_id: str,
    payload: MembershipSuspendIn,
    db: Session = Depends(get_db),
    reviewer: User = Depends(require_roles(UserRole.PLATFORM_ADMIN, UserRole.FINANCE_REVIEWER)),
) -> PlatformShareQueueItemOut:
    membership = db.get(Membership, membership_id)
    if not membership:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Membership not found.")
    share = db.query(PlatformShare).filter(PlatformShare.membership_id == membership.id).first()
    access = db.query(MemberAccess).filter(MemberAccess.membership_id == membership.id).first()

    membership.payment_status = (
        MembershipPaymentStatus.REFUNDED_CANCELLED if payload.refunded else MembershipPaymentStatus.SUSPENDED
    )
    if access:
        access.exchange_active = False
        access.suspension_reason = payload.reason

    record_audit_event(
        db,
        reviewer.id,
        "member_access.revoked",
        "membership",
        membership.id,
        {"refunded": payload.refunded, "reason": payload.reason},
    )
    db.commit()
    return _serialize_share_item(db, share)
