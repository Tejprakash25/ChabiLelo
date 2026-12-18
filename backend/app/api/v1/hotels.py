from datetime import date

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.enums import UserRole
from app.core.security import hash_password
from app.dependencies.auth import require_roles
from app.models.hotel import (
    Hotel,
    HotelAgreement,
    HotelDocument,
    HotelGroup,
    HotelLicence,
    Property,
    TrainingRecord,
)
from app.models.inventory import DestinationCategory, PropertyCategoryTag, RoomType
from app.models.user import User
from app.schemas.hotel import (
    ApprovalReadinessOut,
    HotelAgreementCreate,
    HotelAgreementOut,
    HotelApplicationCreate,
    HotelDocumentOut,
    HotelDossierOut,
    HotelGroupOut,
    HotelLicenceCreate,
    HotelLicenceOut,
    HotelOut,
    PropertyCategoryAssignIn,
    PropertyOut,
    RoomTypeCreate,
    RoomTypeOut,
    TrainingRecordCreate,
    TrainingRecordOut,
)
from app.services.audit import record_audit_event
from app.services.eligibility import check_hotel_approval_readiness, validate_hotel_eligibility
from app.services.storage import resolve_private_kyc_path, save_private_kyc_file

router = APIRouter()


def _require_hotel_id(current_user: User) -> str:
    if not current_user.hotel_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is not linked to any hotel.")
    return current_user.hotel_id


def build_hotel_dossier(db: Session, hotel_id: str) -> HotelDossierOut:
    hotel = db.get(Hotel, hotel_id)
    if not hotel:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hotel not found.")
    group = db.get(HotelGroup, hotel.hotel_group_id)
    prop = db.query(Property).filter(Property.hotel_id == hotel.id).first()
    docs = db.query(HotelDocument).filter(HotelDocument.hotel_id == hotel.id).order_by(HotelDocument.created_at).all()
    licences = (
        db.query(HotelLicence).filter(HotelLicence.property_id == prop.id).all() if prop else []
    )
    agreements = db.query(HotelAgreement).filter(HotelAgreement.hotel_id == hotel.id).all()
    nominees = db.query(TrainingRecord).filter(TrainingRecord.hotel_id == hotel.id).all()
    room_types = db.query(RoomType).filter(RoomType.property_id == prop.id).all() if prop else []

    cat_slugs: list[str] = []
    if prop:
        rows = (
            db.query(DestinationCategory.slug)
            .join(PropertyCategoryTag, PropertyCategoryTag.category_id == DestinationCategory.id)
            .filter(PropertyCategoryTag.property_id == prop.id)
            .all()
        )
        cat_slugs = [r[0] for r in rows]

    readiness = check_hotel_approval_readiness(db, hotel)
    return HotelDossierOut(
        hotel=HotelOut.model_validate(hotel),
        group=HotelGroupOut.model_validate(group),
        property=PropertyOut.model_validate(prop) if prop else None,
        documents=[HotelDocumentOut.model_validate(d) for d in docs],
        licences=[HotelLicenceOut.model_validate(lic) for lic in licences],
        agreements=[HotelAgreementOut.model_validate(a) for a in agreements],
        training_nominees=[TrainingRecordOut.model_validate(t) for t in nominees],
        room_types=[RoomTypeOut.model_validate(rt) for rt in room_types],
        category_slugs=cat_slugs,
        readiness=ApprovalReadinessOut(**readiness),
    )


@router.get("/categories")
def list_destination_categories(db: Session = Depends(get_db)) -> list[dict[str, str]]:
    rows = db.query(DestinationCategory).order_by(DestinationCategory.name).all()
    return [{"slug": r.slug, "name": r.name, "group": r.group.value} for r in rows]


@router.post("/apply", response_model=HotelOut, status_code=status.HTTP_201_CREATED)
def apply_as_hotel(payload: HotelApplicationCreate, db: Session = Depends(get_db)) -> Hotel:
    """Public onboarding application enforcing 40-room minimum & <=5-hotel group cap."""
    normalized_owner_pan = payload.owner_pan.strip().upper() if payload.owner_pan else None
    validate_hotel_eligibility(
        db=db,
        total_guest_rooms=payload.total_guest_rooms,
        declared_total_hotels_in_group=payload.declared_total_hotels_in_group,
        owner_pan=normalized_owner_pan,
    )

    if payload.hotel_admin_email:
        existing_user = db.query(User).filter(User.email == str(payload.hotel_admin_email)).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this hotel_admin_email already exists.",
            )

    group = HotelGroup(
        group_name=payload.group_name,
        primary_owner_name=payload.primary_owner_name,
        owner_pan=normalized_owner_pan,
        declared_total_hotels=payload.declared_total_hotels_in_group,
    )
    db.add(group)
    db.flush()

    hotel = Hotel(
        hotel_group_id=group.id,
        legal_entity_name=payload.legal_entity_name,
        trading_name=payload.trading_name,
        business_constitution=payload.business_constitution,
        pan_number=payload.pan_number.strip().upper(),
        gstin=payload.gstin.strip().upper() if payload.gstin else None,
        authorized_signatory_name=payload.authorized_signatory_name,
        contact_email=str(payload.contact_email),
        contact_phone=payload.contact_phone,
        affidavit_accepted=payload.affidavit_accepted,
    )
    db.add(hotel)
    db.flush()

    prop = Property(
        hotel_id=hotel.id,
        property_name=payload.property_name,
        address=payload.address,
        city=payload.city,
        state=payload.state,
        region=payload.region,
        property_type=payload.property_type,
        total_guest_rooms=payload.total_guest_rooms,
        amenities_summary=payload.amenities_summary,
        extra_charges_disclosure=payload.extra_charges_disclosure,
    )
    db.add(prop)

    if payload.training_nominee_name and payload.training_nominee_contact:
        db.add(
            TrainingRecord(
                hotel_id=hotel.id,
                nominee_name=payload.training_nominee_name,
                nominee_contact=payload.training_nominee_contact,
            )
        )

    if payload.hotel_admin_email and payload.hotel_admin_password:
        db.add(
            User(
                email=str(payload.hotel_admin_email),
                phone=payload.contact_phone,
                full_name=payload.authorized_signatory_name,
                password_hash=hash_password(payload.hotel_admin_password),
                role=UserRole.HOTEL_ADMIN,
                hotel_id=hotel.id,
            )
        )

    record_audit_event(
        db,
        None,
        "hotel.applied",
        "hotel",
        hotel.id,
        {"rooms": payload.total_guest_rooms, "group_hotels": payload.declared_total_hotels_in_group},
    )
    db.commit()
    db.refresh(hotel)
    return hotel


@router.get("/me/dossier", response_model=HotelDossierOut)
def get_my_hotel_dossier(
    current_user: User = Depends(require_roles(UserRole.HOTEL_ADMIN, UserRole.HOTEL_STAFF)),
    db: Session = Depends(get_db),
) -> HotelDossierOut:
    hotel_id = _require_hotel_id(current_user)
    return build_hotel_dossier(db, hotel_id)


@router.post("/me/affidavit/accept", response_model=HotelOut)
def accept_my_affidavit(
    current_user: User = Depends(require_roles(UserRole.HOTEL_ADMIN)),
    db: Session = Depends(get_db),
) -> Hotel:
    hotel_id = _require_hotel_id(current_user)
    hotel = db.get(Hotel, hotel_id)
    if not hotel:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hotel not found.")
    hotel.affidavit_accepted = True
    record_audit_event(db, current_user.id, "hotel.affidavit_accepted", "hotel", hotel.id)
    db.commit()
    db.refresh(hotel)
    return hotel


@router.post("/me/documents", response_model=HotelDocumentOut, status_code=status.HTTP_201_CREATED)
async def upload_kyc_document(
    document_type: str = Form(...),
    expiry_date: date | None = Form(default=None),
    file: UploadFile = File(...),
    current_user: User = Depends(require_roles(UserRole.HOTEL_ADMIN, UserRole.HOTEL_STAFF)),
    db: Session = Depends(get_db),
) -> HotelDocument:
    hotel_id = _require_hotel_id(current_user)
    storage_key = await save_private_kyc_file(hotel_id, file)
    doc = HotelDocument(
        hotel_id=hotel_id,
        document_type=document_type.strip().lower(),
        storage_key=storage_key,
        expiry_date=expiry_date,
    )
    db.add(doc)
    db.flush()
    record_audit_event(
        db,
        current_user.id,
        "document.uploaded",
        "hotel_document",
        doc.id,
        {"hotel_id": hotel_id, "document_type": doc.document_type},
    )
    db.commit()
    db.refresh(doc)
    return doc


@router.get("/me/documents/{doc_id}/download")
def download_own_kyc_document(
    doc_id: str,
    current_user: User = Depends(require_roles(UserRole.HOTEL_ADMIN, UserRole.HOTEL_STAFF)),
    db: Session = Depends(get_db),
) -> FileResponse:
    hotel_id = _require_hotel_id(current_user)
    doc = db.get(HotelDocument, doc_id)
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
    if doc.hotel_id != hotel_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied to another hotel's document.")
    file_path = resolve_private_kyc_path(doc.storage_key)
    return FileResponse(path=str(file_path), filename=file_path.name)


@router.post("/me/licences", response_model=HotelLicenceOut, status_code=status.HTTP_201_CREATED)
def add_hotel_licence(
    payload: HotelLicenceCreate,
    current_user: User = Depends(require_roles(UserRole.HOTEL_ADMIN, UserRole.HOTEL_STAFF)),
    db: Session = Depends(get_db),
) -> HotelLicence:
    hotel_id = _require_hotel_id(current_user)
    prop = db.query(Property).filter(Property.hotel_id == hotel_id).first()
    if not prop:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property not found.")
    lic = HotelLicence(
        property_id=prop.id,
        licence_type=payload.licence_type.strip().lower(),
        licence_number=payload.licence_number.strip(),
        issuer=payload.issuer,
        expiry_date=payload.expiry_date,
    )
    db.add(lic)
    db.flush()
    record_audit_event(db, current_user.id, "licence.added", "hotel_licence", lic.id, {"type": lic.licence_type})
    db.commit()
    db.refresh(lic)
    return lic


@router.post("/me/agreement", response_model=HotelAgreementOut, status_code=status.HTTP_201_CREATED)
def record_hotel_agreement(
    payload: HotelAgreementCreate,
    current_user: User = Depends(require_roles(UserRole.HOTEL_ADMIN)),
    db: Session = Depends(get_db),
) -> HotelAgreement:
    hotel_id = _require_hotel_id(current_user)
    agr = HotelAgreement(
        hotel_id=hotel_id,
        agreement_version=payload.agreement_version,
        signed_date=payload.signed_date,
        is_active=True,
    )
    db.add(agr)
    db.flush()
    record_audit_event(db, current_user.id, "agreement.recorded", "hotel_agreement", agr.id)
    db.commit()
    db.refresh(agr)
    return agr


@router.post("/me/training-nominees", response_model=TrainingRecordOut, status_code=status.HTTP_201_CREATED)
def add_training_nominee(
    payload: TrainingRecordCreate,
    current_user: User = Depends(require_roles(UserRole.HOTEL_ADMIN, UserRole.HOTEL_STAFF)),
    db: Session = Depends(get_db),
) -> TrainingRecord:
    hotel_id = _require_hotel_id(current_user)
    rec = TrainingRecord(
        hotel_id=hotel_id,
        nominee_name=payload.nominee_name,
        nominee_contact=payload.nominee_contact,
    )
    db.add(rec)
    db.flush()
    record_audit_event(db, current_user.id, "training.nominee_added", "training_record", rec.id)
    db.commit()
    db.refresh(rec)
    return rec


@router.post("/me/room-types", response_model=RoomTypeOut, status_code=status.HTTP_201_CREATED)
def create_room_type(
    payload: RoomTypeCreate,
    current_user: User = Depends(require_roles(UserRole.HOTEL_ADMIN, UserRole.HOTEL_STAFF)),
    db: Session = Depends(get_db),
) -> RoomType:
    hotel_id = _require_hotel_id(current_user)
    prop = db.query(Property).filter(Property.hotel_id == hotel_id).first()
    if not prop:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property not found.")
    rt = RoomType(
        property_id=prop.id,
        name=payload.name,
        standard_occupancy=payload.standard_occupancy,
        included_facilities=payload.included_facilities,
        excluded_services=payload.excluded_services,
    )
    db.add(rt)
    db.commit()
    db.refresh(rt)
    return rt


@router.put("/me/categories")
def assign_property_categories(
    payload: PropertyCategoryAssignIn,
    current_user: User = Depends(require_roles(UserRole.HOTEL_ADMIN, UserRole.HOTEL_STAFF)),
    db: Session = Depends(get_db),
) -> dict[str, list[str]]:
    hotel_id = _require_hotel_id(current_user)
    prop = db.query(Property).filter(Property.hotel_id == hotel_id).first()
    if not prop:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property not found.")

    categories = db.query(DestinationCategory).filter(DestinationCategory.slug.in_(payload.category_slugs)).all()
    db.query(PropertyCategoryTag).filter(PropertyCategoryTag.property_id == prop.id).delete()
    for cat in categories:
        db.add(PropertyCategoryTag(property_id=prop.id, category_id=cat.id))

    db.commit()
    return {"assigned_slugs": [c.slug for c in categories]}
