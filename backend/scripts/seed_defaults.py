from app.core.database import Base, SessionLocal, engine
from app.core.enums import BusinessConstitution, DestinationCategoryGroup, HotelStatus, UserRole
from app.core.security import hash_password
from app.models.config import PlatformConfig
from app.models.hotel import Hotel, HotelGroup, Property, TrainingRecord
from app.models.inventory import DestinationCategory
from app.models.user import User

DEFAULT_CONFIGS = [
    ("min_property_rooms", "40", "GATE", True, "Minimum guest rooms per property (non-negotiable)."),
    ("max_hotels_per_group", "5", "D09", True, "Maximum hotels per owner/company/group."),
    ("platform_share_percent", "20.00", "D06", True, "Compulsory platform revenue share % excl. GST."),
    ("six_month_rule_mode", "TBD", "D01", False, "Waiting period vs validity vs onboarding period."),
    ("room_contribution_unit", "room_nights", "D03", False, "rooms or room_nights."),
    ("exchange_balance_formula", "TBD", "D04", False, "Imbalance prevention rule."),
    ("collection_architecture", "hotel_collects_remits_20", "D05", False, "Hotel vs platform vs split settlement."),
    ("booking_confirmation_mode", "hotel_approval", "D14", False, "hotel_approval or instant_confirmed."),
    ("training_required_before_sales", "true", "D12", False, "Require sales training completion prior to selling."),
    ("inflation_adjustment_policy", "TBD", "D11", False, "CPI index, cap, frequency, and notice period."),
]

DEFAULT_CATEGORIES = [
    ("pilgrimage-temples", "Pilgrimage & Temple Towns", DestinationCategoryGroup.PILGRIMAGE),
    ("spiritual-retreats", "Spiritual & Meditation Retreats", DestinationCategoryGroup.PILGRIMAGE),
    ("beach-resorts", "Beach & Seashore Resorts", DestinationCategoryGroup.BEACH),
    ("coastal-island", "Coastal & Island Stays", DestinationCategoryGroup.BEACH),
    ("riverfront-stays", "Riverfront & Riverside Stays", DestinationCategoryGroup.RIVER_LAKE),
    ("lakeside-properties", "Lakeside Properties", DestinationCategoryGroup.RIVER_LAKE),
    ("jungle-wildlife", "Jungle, Forest & Wildlife Resorts", DestinationCategoryGroup.JUNGLE_WILDLIFE),
    ("eco-nature", "Nature & Eco-Resorts", DestinationCategoryGroup.JUNGLE_WILDLIFE),
    ("himalayan-hill-stations", "Himalayan & Hill Stations", DestinationCategoryGroup.HIMALAYAN_MOUNTAIN),
    ("mountain-snow", "Mountain, Valley & Snow Stays", DestinationCategoryGroup.HIMALAYAN_MOUNTAIN),
    ("city-business", "City, Metro & Business Hubs", DestinationCategoryGroup.CITY_BUSINESS),
    ("airport-hotels", "Airport & Commercial Centres", DestinationCategoryGroup.CITY_BUSINESS),
    ("heritage-palace", "Heritage & Palace Properties", DestinationCategoryGroup.SPECIAL),
    ("desert-resorts", "Desert Resorts", DestinationCategoryGroup.SPECIAL),
    ("wellness-spa", "Wellness & Spa Resorts", DestinationCategoryGroup.SPECIAL),
]


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        for key, value, ref, finalized, desc in DEFAULT_CONFIGS:
            if not db.query(PlatformConfig).filter(PlatformConfig.key == key).first():
                db.add(PlatformConfig(key=key, value=value, decision_ref=ref, is_finalized=finalized, description=desc))

        for slug, name, group in DEFAULT_CATEGORIES:
            if not db.query(DestinationCategory).filter(DestinationCategory.slug == slug).first():
                db.add(DestinationCategory(slug=slug, name=name, group=group))

        # Dev Platform Admin
        if not db.query(User).filter(User.email == "admin@chabilelo.in").first():
            db.add(
                User(
                    email="admin@chabilelo.in",
                    phone="+91-9000000001",
                    full_name="Goodlad Twinstars Admin",
                    password_hash=hash_password("Admin@123"),
                    role=UserRole.PLATFORM_ADMIN,
                )
            )

        # Dev Sample Applicant Hotel (45 rooms, Lonavala) + Hotel Admin user
        if not db.query(User).filter(User.email == "hotel@chabilelo.in").first():
            grp = HotelGroup(
                group_name="Sahyadri Hospitality Group",
                primary_owner_name="Rohan Deshmukh",
                owner_pan="ABCDE1234F",
                declared_total_hotels=2,
            )
            db.add(grp)
            db.flush()

            hotel = Hotel(
                hotel_group_id=grp.id,
                legal_entity_name="Sahyadri Valley Resorts Pvt Ltd",
                trading_name="Sahyadri Crest Resort",
                business_constitution=BusinessConstitution.COMPANY,
                pan_number="AABCS1429B",
                gstin="27AABCS1429B1Z5",
                authorized_signatory_name="Rohan Deshmukh",
                contact_email="hotel@chabilelo.in",
                contact_phone="+91-9822001122",
                status=HotelStatus.APPLIED,
                affidavit_accepted=True,
            )
            db.add(hotel)
            db.flush()

            db.add(
                Property(
                    hotel_id=hotel.id,
                    property_name="Sahyadri Crest Resort Lonavala",
                    address="Old Mumbai-Pune Highway, Tungarli, Lonavala",
                    city="Lonavala",
                    state="Maharashtra",
                    region="Western Ghats",
                    property_type="Resort",
                    total_guest_rooms=45,
                    amenities_summary="AC, Wi-Fi, Parking, Restaurant",
                    extra_charges_disclosure="Meals, beverages, and spa billed directly at property. GST extra.",
                )
            )
            db.add(
                TrainingRecord(
                    hotel_id=hotel.id,
                    nominee_name="Sneha Kulkarni",
                    nominee_contact="+91-9822003344",
                )
            )
            db.add(
                User(
                    email="hotel@chabilelo.in",
                    phone="+91-9822001122",
                    full_name="Rohan Deshmukh",
                    password_hash=hash_password("Hotel@123"),
                    role=UserRole.HOTEL_ADMIN,
                    hotel_id=hotel.id,
                )
            )

        # Dev Unverified Member
        if not db.query(User).filter(User.email == "member@chabilelo.in").first():
            db.add(
                User(
                    email="member@chabilelo.in",
                    phone="+91-9000000003",
                    full_name="Demo Member",
                    password_hash=hash_password("Member@123"),
                    role=UserRole.MEMBER,
                )
            )

        db.commit()
        print("Seeded ChabiLelo defaults, DestinationCategories, and Phase 2 dev accounts.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
