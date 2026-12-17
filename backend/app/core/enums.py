from enum import Enum


class UserRole(str, Enum):
    PLATFORM_ADMIN = "platform_admin"
    FINANCE_REVIEWER = "finance_reviewer"
    COMPLIANCE_REVIEWER = "compliance_reviewer"
    HOTEL_ADMIN = "hotel_admin"
    HOTEL_STAFF = "hotel_staff"
    MEMBER = "member"


class BusinessConstitution(str, Enum):
    PROPRIETORSHIP = "proprietorship"
    PARTNERSHIP = "partnership"
    LLP = "llp"
    COMPANY = "company"
    OTHER = "other"


class HotelStatus(str, Enum):
    APPLIED = "applied"
    UNDER_REVIEW = "under_review"
    CORRECTION_REQUIRED = "correction_required"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUSPENDED = "suspended"


class VerificationStatus(str, Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"
    EXPIRED = "expired"


class MembershipPaymentStatus(str, Enum):
    DRAFT = "draft"
    SOLD_AWAITING_REMITTANCE = "sold_awaiting_remittance"
    PARTIALLY_PAID = "partially_paid"
    PAYMENT_SUBMITTED_PENDING = "payment_submitted_pending"
    VERIFIED_ACTIVE = "verified_active"
    REJECTED_MISMATCH = "rejected_mismatch"
    REFUNDED_CANCELLED = "refunded_cancelled"
    SUSPENDED = "suspended"


class BookingStatus(str, Enum):
    REQUESTED = "requested"
    CONFIRMED = "confirmed"
    REJECTED = "rejected"
    CANCELLED = "cancelled"
    CHECKED_IN = "checked_in"
    COMPLETED = "completed"
    NO_SHOW = "no_show"


class SeasonType(str, Enum):
    REGULAR = "regular"
    PEAK = "peak"
    HOLIDAY = "holiday"


class DestinationCategoryGroup(str, Enum):
    PILGRIMAGE = "pilgrimage_spiritual"
    BEACH = "beach_seashore"
    RIVER_LAKE = "river_lakeside"
    JUNGLE_WILDLIFE = "jungle_forest_wildlife"
    HIMALAYAN_MOUNTAIN = "himalayan_mountain"
    CITY_BUSINESS = "city_business"
    SPECIAL = "other_special"
