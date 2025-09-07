from pydantic import BaseModel, Field


class RefreshTokenResponse(BaseModel):
    token: str = Field(..., description="Token")
    refresh_token: str = Field(..., description="Refresh token")
    """
    access_token: str = Field(..., description="Access token")
    """
