from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.core.enums import BusinessConstitution, HotelStatus, UserRole
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.audit import AuditLog
from app.models.config import PlatformConfig
from app.models.hotel import Hotel, HotelGroup, Property
from app.models.user import User


@pytest.fixture()
def client(tmp_path: Path):
    db_file = tmp_path / "test_phase3.db"
    engine = create_engine(f"sqlite:///{db_file}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    db = TestingSessionLocal()
    db.add(PlatformConfig(key="platform_share_percent", value="20.00", decision_ref="D06", is_finalized=True))

    admin = User(
        email="admin@p3.in",
        full_name="Admin",
        password_hash=hash_password("Admin@123"),
        role=UserRole.PLATFORM_ADMIN,
    )
    db.add(admin)

    def _make_hotel(name: str, email: str, h_status: HotelStatus):
        grp = HotelGroup(group_name=f"{name} Group", primary_owner_name="Owner", declared_total_hotels=1)
        db.add(grp)
        db.flush()
        hotel = Hotel(
            hotel_group_id=grp.id,
            legal_entity_name=f"{name} Pvt Ltd",
            trading_name=name,
            business_constitution=BusinessConstitution.COMPANY,
            pan_number="AABCP1234K",
            authorized_signatory_name="Owner",
            contact_email=email,
            contact_phone="+91-9900001111",
            status=h_status,
            affidavit_accepted=True,
        )
        db.add(hotel)
        db.flush()
        db.add(
            Property(
                hotel_id=hotel.id,
                property_name=f"{name} Resort",
                address="Hill Road",
                city="Lonavala",
                state="Maharashtra",
                total_guest_rooms=50,
                is_listed=(h_status == HotelStatus.APPROVED),
            )
        )
        u = User(
            email=email,
            full_name=f"{name} Admin",
            password_hash=hash_password("Hotel@123"),
            role=UserRole.HOTEL_ADMIN,
            hotel_id=hotel.id,
        )
        db.add(u)
        db.flush()
        return hotel, u

    _, approved_u = _make_hotel("Approved Crest", "approved@p3.in", HotelStatus.APPROVED)
    _, pending_u = _make_hotel("Pending Valley", "pending@p3.in", HotelStatus.APPLIED)
    _, other_u = _make_hotel("Other Shores", "other@p3.in", HotelStatus.APPROVED)

    db.commit()
    admin_tok = create_access_token(admin.id, admin.role.value)
    approved_tok = create_access_token(approved_u.id, approved_u.role.value, approved_u.hotel_id)
    pending_tok = create_access_token(pending_u.id, pending_u.role.value, pending_u.hotel_id)
    other_tok = create_access_token(other_u.id, other_u.role.value, other_u.hotel_id)
    db.close()

    with TestClient(app) as tc:
        tc.admin_headers = {"Authorization": f"Bearer {admin_tok}"}
        tc.approved_hotel_headers = {"Authorization": f"Bearer {approved_tok}"}
        tc.pending_hotel_headers = {"Authorization": f"Bearer {pending_tok}"}
        tc.other_hotel_headers = {"Authorization": f"Bearer {other_tok}"}
        tc.session_factory = TestingSessionLocal
        yield tc

    app.dependency_overrides.clear()


def test_unapproved_hotel_cannot_sell_membership(client: TestClient):
    plan = client.post(
        "/api/v1/hotels/me/plans",
        headers=client.pending_hotel_headers,
        json={"plan_name": "Standard 5Y", "base_fee_excl_gst": "500000.00"},
    )
    assert plan.status_code == 201
    sale = client.post(
        "/api/v1/hotels/me/memberships",
        headers=client.pending_hotel_headers,
        json={
            "member_full_name": "Amit Shah",
            "member_email": "amit@member.in",
            "plan_id": plan.json()["id"],
            "gross_fee_excl_gst": "500000.00",
            "customer_payment_reference": "UTR-1001",
        },
    )
    assert sale.status_code == 403


def test_20_percent_gate_blocks_until_verified_and_activates_individually(client: TestClient):
    plan = client.post(
        "/api/v1/hotels/me/plans",
        headers=client.approved_hotel_headers,
        json={"plan_name": "Family 10Y", "duration_months": 120, "annual_nights_entitlement": 7, "base_fee_excl_gst": "500000.00"},
    )
    assert plan.status_code == 201
    plan_id = plan.json()["id"]

    # Create two members at the SAME approved hotel
    m1 = client.post(
        "/api/v1/hotels/me/memberships",
        headers=client.approved_hotel_headers,
        json={
            "member_full_name": "Priya Nair",
            "member_email": "priya@member.in",
            "plan_id": plan_id,
            "gross_fee_excl_gst": "500000.00",
            "discount_amount": "0.00",
            "gst_rate_percent": "18.00",
            "customer_payment_reference": "CUST-001",
        },
    )
    assert m1.status_code == 201
    body1 = m1.json()
    assert body1["share_due_excl_gst"] == "100000.00"
    assert body1["share_gst_due"] == "18000.00"
    assert body1["share_total_due"] == "118000.00"
    assert body1["exchange_active"] is False

    m2 = client.post(
        "/api/v1/hotels/me/memberships",
        headers=client.approved_hotel_headers,
        json={
            "member_full_name": "Karan Mehta",
            "member_email": "karan@member.in",
            "plan_id": plan_id,
            "gross_fee_excl_gst": "500000.00",
            "customer_payment_reference": "CUST-002",
        },
    )
    assert m2.status_code == 201

    tok1 = client.post("/api/v1/auth/login", json={"email": "priya@member.in", "password": "Member@123"}).json()["access_token"]
    tok2 = client.post("/api/v1/auth/login", json={"email": "karan@member.in", "password": "Member@123"}).json()["access_token"]
    m1_headers = {"Authorization": f"Bearer {tok1}"}
    m2_headers = {"Authorization": f"Bearer {tok2}"}

    # Both members MUST be blocked on discovery endpoints
    assert client.get("/api/v1/member/discover/hotels", headers=m1_headers).status_code == 403
    assert client.get("/api/v1/member/discover/categories", headers=m1_headers).status_code == 403
    assert client.get("/api/v1/member/status", headers=m1_headers).json()["exchange_active"] is False

    # Cross-hotel isolation: another hotel cannot submit payment for Hotel 1's share
    cross = client.post(
        f"/api/v1/hotels/me/shares/{body1['share_id']}/submit-payment",
        headers=client.other_hotel_headers,
        json={"remittance_reference": "FAKE-99", "amount_submitted": "118000.00"},
    )
    assert cross.status_code == 403

    # Originating hotel submits payment proof -> member MUST STILL stay locked until Admin verifies
    sub = client.post(
        f"/api/v1/hotels/me/shares/{body1['share_id']}/submit-payment",
        headers=client.approved_hotel_headers,
        json={"remittance_reference": "NEFT-8899", "amount_submitted": "118000.00"},
    )
    assert sub.status_code == 200
    assert sub.json()["exchange_active"] is False
    assert client.get("/api/v1/member/discover/hotels", headers=m1_headers).status_code == 403

    # Short/partial payment MUST fail (422) and keep member locked
    short = client.patch(
        f"/api/v1/admin/shares/{body1['share_id']}/verify",
        headers=client.admin_headers,
        json={"amount_received": "50000.00", "remittance_reference": "NEFT-8899"},
    )
    assert short.status_code == 422
    assert client.get("/api/v1/member/discover/hotels", headers=m1_headers).status_code == 403

    # Exact full 20% + GST verified -> unlocks ONLY Member 1, Member 2 remains locked
    ok = client.patch(
        f"/api/v1/admin/shares/{body1['share_id']}/verify",
        headers=client.admin_headers,
        json={"amount_received": "118000.00", "remittance_reference": "NEFT-8899"},
    )
    assert ok.status_code == 200
    assert ok.json()["exchange_active"] is True

    discover_1 = client.get("/api/v1/member/discover/hotels", headers=m1_headers)
    assert discover_1.status_code == 200
    assert len(discover_1.json()) >= 1
    assert client.get("/api/v1/member/discover/hotels", headers=m2_headers).status_code == 403

    # Suspend/refund revokes Member 1 immediately
    revoked = client.patch(
        f"/api/v1/admin/memberships/{body1['membership_id']}/suspend",
        headers=client.admin_headers,
        json={"reason": "Customer requested refund", "refunded": True},
    )
    assert revoked.status_code == 200
    assert client.get("/api/v1/member/discover/hotels", headers=m1_headers).status_code == 403

    db = client.session_factory()
    actions = {row.action for row in db.query(AuditLog).all()}
    db.close()
    assert {"membership.created", "platform_share.submitted", "platform_share.verified", "member_access.activated", "member_access.revoked"}.issubset(actions)
