from pydantic import BaseModel, Field
from typing import Optional, Any, Union, Dict, List


class BaseResponseSchema(BaseModel):
    data: Dict = {}
    status: bool = Field(False, description="Response Status")
    # message: str = ''
    message: str = Field("Success", description="Response Message")


class UpdateUserResponseSchema(BaseResponseSchema):
    message: str = "User updated"


class GetUserListResponseSchema(BaseModel):
    id: int = Field(..., description="ID")
    email: str = Field(..., description="Email")
    nickname: str = Field(..., description="Nickname")

    class Config:
        orm_mode = True


class LoginResponseSchema(BaseModel):
    token: str = Field(..., description="Token")
    refresh_token: str = Field(..., description="Refresh token")


class TestKafkaRequestSchema(BaseModel):
    ppgData: str = Field(..., description="message")
    appID: str = Field(..., description="message")
    userId: int = Field(..., description="message")
    startTime: str = Field(..., description="message")
    endTime: str = Field(..., description="message")
    prediction: str = Field(..., description="message")
    wearableModelNo: str = Field(..., description="message")
    fasting: str = Field(..., description="message")
    within2HrsMeal: str = Field(..., description="message")
    callbackURL: str = Field(..., description="message")
    isSubscribed: bool = Field(..., description="message")


class TestKafkaResponseSchema(BaseModel):
    message: str = Field(..., description="message")
