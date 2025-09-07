from pydantic import BaseModel, Field
from typing import Union, List
from datetime import datetime, time


class DataPpg(BaseModel):
    ppg: List[int] = None
    timestamp: time


class BgmPredictionRequest(BaseModel):
    userID: int
    wearableModelNo: str
    fasting: bool
    within2HrsMeal: bool
    start: datetime
    end: datetime
    ppgData: Union[List[DataPpg], None] = None


class VerifyTokenRequest(BaseModel):
    token: str = Field(..., description="Token")
