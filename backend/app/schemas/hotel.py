from pydantic import BaseModel, EmailStr, Field

from app.core.enums import BusinessConstitution, HotelStatus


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
    total_guest_rooms: int = Field(..., ge=1, description="Must be >= 40 to pass platform eligibility.")
    affidavit_accepted: bool = False


class HotelOut(BaseModel):
    id: str
    trading_name: str
    legal_entity_name: str
    status: HotelStatus

    model_config = {"from_attributes": True}
