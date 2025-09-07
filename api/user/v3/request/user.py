from pydantic import BaseModel, Field
from typing import Optional, Union
from app.user.schemas.entities.user import UserEntity, TokenRequestEntity


class LoginRequest(BaseModel):
    userID: str = Field(..., description="User ID")
    """
    email: str = Field(..., description="Email")
    password: str = Field(..., description="Password")
    """


class CreateUserRequestSchema(BaseModel):
    client_user_id: Optional[str] = Field(None, description="Client user id")
    device_id: Optional[str] = Field(None, description="Device id")
    # application_id: Optional[str] = Field(None, description="Application id")
    status: Union[str, None] = Field(..., description="Status")
    userID: Optional[int] = Field(None)
    age: Optional[int] = Field(None, description="Age")
    gender: Optional[str] = Field(None, description="Gender")
    weight: Optional[float] = Field(None, description="Weight")
    height: Optional[int] = Field(None, description="Height")
    family_history: Optional[bool] = False
    high_cholesterol: Optional[bool] = False


class UpdateUserRequest(BaseModel):
    user: UserEntity = Field(..., description="User entity")


class RefreshTokenRequest(BaseModel):
    user: TokenRequestEntity = Field(..., description="Token request")
