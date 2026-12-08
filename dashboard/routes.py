from fastapi import APIRouter

from dashboard.auth import router as auth_router
from dashboard.admin import router as admin_router
from dashboard.vps import router as vps_router


api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(admin_router)
api_router.include_router(vps_router)
