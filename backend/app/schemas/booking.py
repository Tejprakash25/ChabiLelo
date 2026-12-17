from datetime import date

from pydantic import BaseModel, Field

from app.core.enums import BookingStatus


class BookingRequestCreate(BaseModel):
    destination_property_id: str
    room_type_id: str
    check_in_date: date
    check_out_date: date
    rooms_count: int = Field(default=1, ge=1)
    guests_count: int = Field(default=2, ge=1)
    disclosures_accepted: bool = Field(
        ..., description="Member must explicitly accept inclusions, exclusions, taxes, and any peak charges."
    )


class BookingOut(BaseModel):
    id: str
    booking_reference: str
    destination_property_id: str
    check_in_date: date
    check_out_date: date
    status: BookingStatus

    model_config = {"from_attributes": True}
