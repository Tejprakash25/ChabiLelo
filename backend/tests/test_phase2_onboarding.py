import io
import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.database import Base, get_db
from app.core.enums import UserRole
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.audit import AuditLog
from app.models.config import PlatformConfig
from app.models.user import User
from app.services.eligibility import MANDATORY_KYC_DOCUMENT_TYPES


@pytest.fixture()
def client(tmp_path: Path):
    db_file = tmp_path / "test_phase2.db"
    engine = create_engine(f"sqlite:///{db_file}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    upload_dir = tmp_path / "kyc_private"
    upload_dir.mkdir(parents=True, exist_ok=True)
    orig_upload_dir = settings.LOCAL_UPLOAD_DIR
    settings.LOCAL_UPLOAD_DIR = str(upload_dir)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # Seed minimal config & admin
    db = TestingSessionLocal()
    db.add(PlatformConfig(key="min_property_rooms", value="40", decision_ref="GATE", is_finalized=True))
    db.add(PlatformConfig(key="max_hotels_per_group", value="5", decision_ref="D09", is_finalized=True))
    admin = User(
        email="admin@test.in",
        full_name="Test Admin",
        password_hash=hash_password("Admin@123"),
        role=UserRole.PLATFORM_ADMIN,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    admin_token = create_access_token(admin.id, admin.role.value)
    db.close()

    with TestClient(app) as tc:
        tc.admin_headers = {"Authorization": f"Bearer {admin_token}"}
        tc.session_factory = TestingSessionLocal
        yield tc

    app.dependency_overrides.clear()
    settings.LOCAL_UPLOAD_DIR = orig_upload_dir


def _sample_application(rooms: int = 40, group_hotels: int = 1, email: str = "owner1@hotel.in", pan: str = "AAAAA1111A"):
    return {
        "group_name": "Konkan Stays Group",
        "primary_owner_name": "Vikram Patil",
        "owner_pan": pan,
        "declared_total_hotels_in_group": group_hotels,
        "legal_entity_name": "Konkan Stays Pvt Ltd",
        "trading_name": "Konkan Breeze Hotel",
        "business_constitution": "company",
        "pan_number": "AABCK1234F",
        "gstin": "27AABCK1234F1Z2",
        "authorized_signatory_name": "Vikram Patil",
        "contact_email": email,
        "contact_phone": "+91-9800001111",
        "property_name": "Konkan Breeze Alibaug",
        "address": "Varsoli Beach Road, Alibaug",
        "city": "Alibaug",
        "state": "Maharashtra",
        "total_guest_rooms": rooms,
        "affidavit_accepted": True,
        "training_nominee_name": "Meera Joshi",
        "training_nominee_contact": "+91-9800002222",
        "hotel_admin_email": email,
        "hotel_admin_password": "Password@123",
    }


def test_39_rooms_rejected_and_40_rooms_accepted(client: TestClient):
    res_39 = client.post("/api/v1/hotels/apply", json=_sample_application(rooms=39, email="r39@hotel.in"))
    assert res_39.status_code == 422
    assert "40" in res_39.json()["detail"]

    res_40 = client.post("/api/v1/hotels/apply", json=_sample_application(rooms=40, email="r40@hotel.in"))
    assert res_40.status_code == 201


def test_5_hotels_allowed_and_6_hotels_rejected(client: TestClient):
    res_5 = client.post("/api/v1/hotels/apply", json=_sample_application(group_hotels=5, email="g5@hotel.in"))
    assert res_5.status_code == 201

    res_6 = client.post("/api/v1/hotels/apply", json=_sample_application(group_hotels=6, email="g6@hotel.in"))
    assert res_6.status_code == 422
    assert "5" in res_6.json()["detail"]


def test_approval_blocked_until_all_mandatory_kyc_docs_verified(client: TestClient):
    apply_res = client.post("/api/v1/hotels/apply", json=_sample_application(rooms=45, email="flow@hotel.in"))
    assert apply_res.status_code == 201
    hotel_id = apply_res.json()["id"]

    # Attempt premature approval -> MUST fail (422)
    premature = client.patch(
        f"/api/v1/admin/hotels/{hotel_id}/status",
        headers=client.admin_headers,
        json={"status": "approved"},
    )
    assert premature.status_code == 422

    # Log in as hotel admin and upload all 5 mandatory KYC documents
    login = client.post("/api/v1/auth/login", json={"email": "flow@hotel.in", "password": "Password@123"})
    assert login.status_code == 200
    hotel_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    uploaded_doc_ids = []
    for doc_type in MANDATORY_KYC_DOCUMENT_TYPES:
        up = client.post(
            "/api/v1/hotels/me/documents",
            headers=hotel_headers,
            data={"document_type": doc_type},
            files={"file": (f"{doc_type}.pdf", io.BytesIO(b"%PDF-1.4 dummy"), "application/pdf")},
        )
        assert up.status_code == 201
        uploaded_doc_ids.append(up.json()["id"])

    # Verify each document as Platform Admin
    for doc_id in uploaded_doc_ids:
        rev = client.patch(
            f"/api/v1/admin/documents/{doc_id}/review",
            headers=client.admin_headers,
            json={"verification_status": "verified", "reviewer_notes": "Checked original"},
        )
        assert rev.status_code == 200

    # Now approval MUST succeed and list the property
    approved = client.patch(
        f"/api/v1/admin/hotels/{hotel_id}/status",
        headers=client.admin_headers,
        json={"status": "approved", "notes": "All checks cleared"},
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"

    # Confirm AuditLog entries were written
    db = client.session_factory()
    actions = {row.action for row in db.query(AuditLog).all()}
    db.close()
    assert {"hotel.applied", "document.uploaded", "document.reviewed", "hotel.approved"}.issubset(actions)


def test_hotel_data_isolation_blocks_cross_hotel_document_download(client: TestClient):
    res_a = client.post("/api/v1/hotels/apply", json=_sample_application(email="a@hotel.in", pan="AAAAA2222A"))
    res_b = client.post("/api/v1/hotels/apply", json=_sample_application(email="b@hotel.in", pan="BBBBB2222B"))
    assert res_a.status_code == 201 and res_b.status_code == 201

    tok_a = client.post("/api/v1/auth/login", json={"email": "a@hotel.in", "password": "Password@123"}).json()["access_token"]
    tok_b = client.post("/api/v1/auth/login", json={"email": "b@hotel.in", "password": "Password@123"}).json()["access_token"]

    up_a = client.post(
        "/api/v1/hotels/me/documents",
        headers={"Authorization": f"Bearer {tok_a}"},
        data={"document_type": "pan_card"},
        files={"file": ("pan.pdf", io.BytesIO(b"%PDF-1.4 secret"), "application/pdf")},
    )
    assert up_a.status_code == 201
    doc_id = up_a.json()["id"]

    # Hotel B attempting to download Hotel A's KYC document MUST receive 403
    leak = client.get(
        f"/api/v1/hotels/me/documents/{doc_id}/download",
        headers={"Authorization": f"Bearer {tok_b}"},
    )
    assert leak.status_code == 403
