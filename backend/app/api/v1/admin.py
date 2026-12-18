from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.v1.hotels import build_hotel_dossier
from app.core.database import get_db
from app.core.enums import HotelStatus, UserRole
from app.dependencies.auth import require_roles
from app.models.config import PlatformConfig
from app.models.hotel import Hotel, HotelDocument, HotelGroup, HotelLicence, Property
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
