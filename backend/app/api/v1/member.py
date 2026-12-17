from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.enums import UserRole
from app.dependencies.auth import require_active_member, require_roles
from app.models.inventory import DestinationCategory
from app.models.membership import MemberAccess, Membership
from app.models.user import User
from app.schemas.membership import MemberAccessStatusOut

router = APIRouter()


@router.get("/status", response_model=MemberAccessStatusOut)
def get_member_status(
    current_user: User = Depends(require_roles(UserRole.MEMBER)),
    db: Session = Depends(get_db),
) -> MemberAccessStatusOut:
    """Always accessible to logged-in members; returns neutral notice if 20% share is unverified."""
    membership = db.query(Membership).filter(Membership.member_user_id == current_user.id).first()
    access = db.query(MemberAccess).filter(MemberAccess.member_user_id == current_user.id).first()

    if not membership or not access or not access.exchange_active:
        return MemberAccessStatusOut(
            membership_code=membership.membership_code if membership else None,
            payment_status=membership.payment_status if membership else None,
            exchange_active=False,
            display_message="Exchange access pending payment verification.",
        )

    return MemberAccessStatusOut(
        membership_code=membership.membership_code,
        payment_status=membership.payment_status,
        exchange_active=True,
        display_message="Your ChabiLelo exchange access is active.",
    )


@router.get("/discover/categories")
def list_categories_for_active_member(
    _: MemberAccess = Depends(require_active_member),
    db: Session = Depends(get_db),
) -> list[dict[str, str]]:
    """GATED: Inactive members receive HTTP 403 and cannot browse destination categories or hotels."""
    categories = db.query(DestinationCategory).order_by(DestinationCategory.name).all()
    return [{"slug": c.slug, "name": c.name, "group": c.group.value} for c in categories]
