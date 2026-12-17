from fastapi import APIRouter

from app.api.v1 import admin, auth, hotels, member

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(admin.router, prefix="/admin", tags=["Admin Portal"])
api_router.include_router(hotels.router, prefix="/hotels", tags=["Hotel Portal"])
api_router.include_router(member.router, prefix="/member", tags=["Member Portal"])
