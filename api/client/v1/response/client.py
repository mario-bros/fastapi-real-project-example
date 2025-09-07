from pydantic import BaseModel, Field
from typing import Optional


class PredictionModelDataResponse(BaseModel):
    prediction_model: Optional[str] = None


class PredictionModelResponse(BaseModel):
    status: bool = Field(..., description="status")
    message: str = Field(..., description="message")
    data: Optional[PredictionModelDataResponse] = None
