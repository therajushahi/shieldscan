from fastapi import APIRouter

from app.api.v1 import auth, billing, scans

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(scans.router, prefix="/scans", tags=["scans"])
api_router.include_router(billing.router, prefix="/billing", tags=["billing"])
