from fastapi import APIRouter, Response

from api.auth.request.auth import RefreshTokenRequest, VerifyTokenRequest
from api.auth.response.auth import RefreshTokenResponse
from app.auth.services.jwt import JwtService
from app.user.schemas import ExceptionResponseSchema

auth_router = APIRouter()


@auth_router.post(
    "/refresh",
    response_model=RefreshTokenResponse,
    responses={"400": {"model": ExceptionResponseSchema}},
)
async def refresh_token(request: RefreshTokenRequest):
    """
    jwt_payload = {
        'userID': request.userID
    }

    access_token = await JwtService().generate_jwt_without_expiration(jwt_payload)
    return {"access_token": access_token.access_token}
    """

    token = await JwtService().create_refresh_token(
        token=request.token, refresh_token=request.refresh_token
    )

    return {"token": token.token, "refresh_token": token.refresh_token}


@auth_router.post("/verify")
async def verify_token(request: VerifyTokenRequest):
    await JwtService().verify_token(token=request.token)
    return Response(status_code=200)
