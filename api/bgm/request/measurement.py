from pydantic import BaseModel, Field
from typing import Union, List


class MeasurementCallbackHeader(BaseModel):
    header_key: str = Field(..., description="Header key")
    header_value: str = Field(..., description="Header value")


class SubscribeMeasurementRequest(BaseModel):
    callback_url: str = Field(..., description="Callback url")
    callback_headers: Union[List[MeasurementCallbackHeader], None] = None
