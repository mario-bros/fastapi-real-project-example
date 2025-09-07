from typing import Dict
from pydantic import BaseModel, Field
from app.user.schemas.user import BaseResponseSchema
from app.user.schemas.entities.user import UserEntity
from app.user.schemas.entities.device import DeviceEntity


class LoginResponse(BaseModel):
    token: str = Field(..., description="Token")
    refresh_token: str = Field(..., description="Refresh token")


class UserResponseSchema(BaseResponseSchema):
    data: UserEntity = {}
    message: str = "User found"


class CreateUserResponseSchema(BaseResponseSchema):
    data: DeviceEntity = {}
    message: str = "User created"


class UpdateUserResponse(BaseResponseSchema):
    # data: Dict = Field(..., description="data")
    message: str = "User updated"


class RefreshTokenResponse(BaseResponseSchema):
    # token: str = Field("", description="Token")
    message: str = Field("Token retrieved", description="Refresh token")
