from datetime import date, datetime

from pydantic import BaseModel, EmailStr, Field

from app.core.enums import BusinessConstitution, HotelStatus, VerificationStatus


class HotelApplicationCreate(BaseModel):
    group_name: str = Field(..., min_length=2, max_length=200)
    primary_owner_name: str = Field(..., min_length=2, max_length=200)
    owner_pan: str | None = Field(default=None, max_length=20)
    declared_total_hotels_in_group: int = Field(..., ge=1)

    legal_entity_name: str = Field(..., min_length=2, max_length=255)
    trading_name: str = Field(..., min_length=2, max_length=255)
    business_constitution: BusinessConstitution
    pan_number: str = Field(..., min_length=10, max_length=20)
    gstin: str | None = Field(default=None, max_length=20)
    authorized_signatory_name: str = Field(..., min_length=2, max_length=150)
    contact_email: EmailStr
    contact_phone: str = Field(..., min_length=8, max_length=20)

    property_name: str = Field(..., min_length=2, max_length=255)
    address: str
    city: str
    state: str
    region: str | None = None
    property_type: str = "Hotel"
    total_guest_rooms: int = Field(..., ge=1, description="Must be >= 40 to pass platform eligibility.")
    amenities_summary: str | None = None
    extra_charges_disclosure: str | None = None
    affidavit_accepted: bool = False

    # Optional initial sales-training nominee & portal admin account creation
    training_nominee_name: str | None = Field(default=None, max_length=150)
    training_nominee_contact: str | None = Field(default=None, max_length=100)
    hotel_admin_email: EmailStr | None = None
    hotel_admin_password: str | None = Field(default=None, min_length=6, max_length=100)


class HotelOut(BaseModel):
    id: str
    trading_name: str
    legal_entity_name: str
    status: HotelStatus
    affidavit_accepted: bool

    model_config = {"from_attributes": True}


class HotelGroupOut(BaseModel):
    id: str
    group_name: str
    primary_owner_name: str
    owner_pan: str | None
    declared_total_hotels: int

    model_config = {"from_attributes": True}


class PropertyOut(BaseModel):
    id: str
    property_name: str
    address: str
    city: str
    state: str
    region: str | None
    property_type: str
    total_guest_rooms: int
    amenities_summary: str | None
    extra_charges_disclosure: str | None
    is_listed: bool

    model_config = {"from_attributes": True}


class HotelDocumentOut(BaseModel):
    id: str
    hotel_id: str
    document_type: str
    storage_key: str
    verification_status: VerificationStatus
    reviewer_notes: str | None
    verified_by_user_id: str | None
    verified_at: datetime | None
    expiry_date: date | None

    model_config = {"from_attributes": True}


class HotelDocumentReviewIn(BaseModel):
    verification_status: VerificationStatus
    reviewer_notes: str | None = Field(default=None, max_length=500)


class HotelLicenceCreate(BaseModel):
    licence_type: str = Field(..., min_length=2, max_length=100)
    licence_number: str = Field(..., min_length=2, max_length=120)
    issuer: str | None = Field(default=None, max_length=150)
    expiry_date: date | None = None


class HotelLicenceOut(BaseModel):
    id: str
    property_id: str
    licence_type: str
    licence_number: str
    issuer: str | None
    expiry_date: date | None
    status: VerificationStatus

    model_config = {"from_attributes": True}


class HotelAgreementCreate(BaseModel):
    agreement_version: str = Field(..., min_length=1, max_length=50)
    signed_date: date | None = None


class HotelAgreementOut(BaseModel):
    id: str
    hotel_id: str
    agreement_version: str
    signed_date: date | None
    is_active: bool

    model_config = {"from_attributes": True}


class TrainingRecordCreate(BaseModel):
    nominee_name: str = Field(..., min_length=2, max_length=150)
    nominee_contact: str = Field(..., min_length=5, max_length=100)


class TrainingRecordOut(BaseModel):
    id: str
    hotel_id: str
    nominee_name: str
    nominee_contact: str
    fee_paid: bool
    completed: bool

    model_config = {"from_attributes": True}


class RoomTypeCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    standard_occupancy: int = Field(default=2, ge=1, le=8)
    included_facilities: str | None = None
    excluded_services: str | None = None


class RoomTypeOut(BaseModel):
    id: str
    property_id: str
    name: str
    standard_occupancy: int
    included_facilities: str | None
    excluded_services: str | None

    model_config = {"from_attributes": True}


class PropertyCategoryAssignIn(BaseModel):
    category_slugs: list[str]


class ApprovalReadinessOut(BaseModel):
    is_ready: bool
    rooms_ok: bool
    group_ok: bool
    affidavit_accepted: bool
    verified_mandatory_docs: int
    required_mandatory_docs: int
    training_nominees_count: int
    missing_items: list[str]


class HotelQueueItemOut(BaseModel):
    id: str
    trading_name: str
    legal_entity_name: str
    city: str | None = None
    state: str | None = None
    total_guest_rooms: int
    declared_total_hotels: int
    status: HotelStatus
    readiness: ApprovalReadinessOut


class HotelDossierOut(BaseModel):
    hotel: HotelOut
    group: HotelGroupOut
    property: PropertyOut | None
    documents: list[HotelDocumentOut]
    licences: list[HotelLicenceOut]
    agreements: list[HotelAgreementOut]
    training_nominees: list[TrainingRecordOut]
    room_types: list[RoomTypeOut]
    category_slugs: list[str]
    readiness: ApprovalReadinessOut


class HotelStatusUpdateIn(BaseModel):
    status: HotelStatus
    notes: str | None = Field(default=None, max_length=500)
