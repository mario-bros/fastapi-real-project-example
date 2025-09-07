from typing import Optional
import logging
from fastapi import APIRouter, Depends, Request, Header

from api.user.v3.request.user import (
    CreateUserRequestSchema,
    UpdateUserRequest,
    RefreshTokenRequest,
)
from api.user.v3.response.user import (
    UserResponseSchema,
    CreateUserResponseSchema,
    UpdateUserResponse,
    RefreshTokenResponse,
)

from app.user.schemas import (
    ExceptionResponseSchema,
    TestKafkaRequestSchema,
    TestKafkaResponseSchema,
)
from app.user.services import UserService
from core.fastapi.dependencies.permission import JWTBearer


user_router = APIRouter()
logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO
)
log = logging.getLogger(__name__)


@user_router.get(
    "/{user_id}",
    response_model=UserResponseSchema,
    response_model_exclude_unset=True,
    responses={"400": {"model": ExceptionResponseSchema}},
    dependencies=[Depends(JWTBearer())],
)
async def get_user(
    user_id: int,
    Authorization: Optional[str] = Header(),
    access_token: Optional[str] = Header(convert_underscores=True),
):
    userResp = await UserService().get_user(user_id, Authorization, access_token)
    return userResp


@user_router.post(
    "",
    response_model_exclude_unset=True,
    response_model=CreateUserResponseSchema,
    responses={"400": {"model": ExceptionResponseSchema}},
)
async def create_user(
    request: CreateUserRequestSchema,
    access_token: Optional[str] = Header(convert_underscores=True),
):
    deviceResp = await UserService().create_user(request, access_token)
    return deviceResp


@user_router.put(
    "/{user_id}",
    response_model_exclude_unset=True,
    response_model=UpdateUserResponse,
    responses={"400": {"model": ExceptionResponseSchema}},
    dependencies=[Depends(JWTBearer())],
)
async def update_user(
    user_id: int,
    request: UpdateUserRequest,
    Authorization: Optional[str] = Header(None),
    access_token: Optional[str] = Header(convert_underscores=True),
):
    deviceResp = await UserService().update_user(
        user_id, request, Authorization, access_token
    )
    return deviceResp


@user_router.post(
    "/refresh_token",
    response_model=RefreshTokenResponse,
    responses={"400": {"model": ExceptionResponseSchema}},
)
async def refresh_token(
    request: RefreshTokenRequest,
    access_token: Optional[str] = Header(convert_underscores=True),
):
    refreshTokenResp = await UserService().refresh_token(request, access_token)
    return refreshTokenResp


@user_router.post(
    "/test-kafka",
    response_model=TestKafkaResponseSchema,
    responses={"400": {"model": ExceptionResponseSchema}},
)
async def test_kafka(request: TestKafkaRequestSchema):
    response = await UserService().test_kafka(**request.dict())
    return {"message": response.message}
