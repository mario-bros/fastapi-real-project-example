from pydantic import BaseModel, Field
from typing import Union, List
from .bgm import StatusResponse


class MeasurementData(BaseModel):
    measurement_id: str
    user_id: int
    start_time: str
    end_time: str
    model_no: str
    bg_classification: str = None
    probability: str = None
    fasting: bool
    within_2hrs_meal: bool
    completed_progress: bool = None


class MeasurementResponse(BaseModel):
    data: Union[MeasurementData, None] = None
    status: Union[StatusResponse, None] = None


class MeasurementByDateResponse(BaseModel):
    data: List[object] = None
    status: Union[StatusResponse, None] = None


class SubscribeMeasurementResponse(BaseModel):
    message: str
    success: bool


class UnsubscribeMeasurementResponse(SubscribeMeasurementResponse):
    pass
