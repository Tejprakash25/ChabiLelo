from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.enums import HotelStatus, UserRole
from app.dependencies.auth import require_roles
from app.models.config import PlatformConfig
from app.models.hotel import Hotel
from app.models.user import User
from app.schemas.common import PlatformConfigOut, PlatformConfigUpdate
from app.schemas.hotel import HotelOut
from app.services.audit import record_audit_event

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


@router.get("/hotels/pending", response_model=list[HotelOut])
def list_pending_hotels(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.PLATFORM_ADMIN, UserRole.COMPLIANCE_REVIEWER)),
) -> list[Hotel]:
    return db.query(Hotel).filter(Hotel.status.in_([HotelStatus.APPLIED, HotelStatus.UNDER_REVIEW])).all()
