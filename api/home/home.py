from fastapi import APIRouter, Response, Depends

from core.fastapi.dependencies import PermissionDependency, AllowAll

home_router = APIRouter()


@home_router.get(
    "/bgm-revamp/health", dependencies=[Depends(PermissionDependency([AllowAll]))]
)
async def home():
    return Response(status_code=200, content="Health Check is OK!")
