from fastapi import APIRouter

from api.user.v3.user import user_router as user_v3_router
from api.auth.auth import auth_router
from api.client.v1.client import client_router

from api.bgm.bgm import bgm_router
from api.bgm.risk_level import risk_level_router
from api.bgm.measurement import measurement_router


router = APIRouter()
router.include_router(user_v3_router, prefix="/bgem/api/v3/users", tags=["User"])
router.include_router(auth_router, prefix="/bgem/api/v3/auth", tags=["Auth"])
# router.include_router(
#     client_router, prefix="/bgm-revamp/api/v3/client", tags=["Client"]
# )
router.include_router(bgm_router, prefix="/bgem/api/v3", tags=["Bgem"])
router.include_router(
    measurement_router, prefix="/bgem/api/v3/measurement", tags=["Measurement"]
)
router.include_router(
    risk_level_router, prefix="/bgem/api/v3/risk_level", tags=["RiskLevel"]
)


__all__ = ["router"]
