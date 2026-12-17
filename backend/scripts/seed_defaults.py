from app.core.database import Base, SessionLocal, engine
from app.core.enums import DestinationCategoryGroup
from app.models.config import PlatformConfig
from app.models.inventory import DestinationCategory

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

        db.commit()
        print("Seeded ChabiLelo default PlatformConfig (D01-D18) and DestinationCategories.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
