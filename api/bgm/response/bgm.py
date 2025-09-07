from pydantic import BaseModel, Field
from typing import Union, List


class StatusResponse(BaseModel):
    message: str
    success: bool


class MeasurementID(BaseModel):
    measurement_id: str


class KafkaPredictionResponseSchema(BaseModel):
    data: Union[MeasurementID, None] = None
    status: Union[StatusResponse, None] = None
