from pydantic import BaseModel, Field
from typing import Union, List
from .bgm import StatusResponse
from .measurement import MeasurementData


class DiabeticRiskLevel(BaseModel):
    current_level: int
    insights: str
    tips: List[str] = None


class DiabeticRiskLevelCurrent(BaseModel):
    current_level: int
    risk_code: str
    insights: str
    tips: List[str] = None
    measurement_id: str
    start_time: str
    end_time: str


class DiabeticRiskLevelDefault(BaseModel):
    default_level: int
    default_insights: str
    default_tips: List[str] = None


class DiabeticRiskLevelCurrentDay(BaseModel):
    risk_data: Union[DiabeticRiskLevelCurrent, None] = None
    measurement_data: Union[MeasurementData, None] = None


class DiabeticRiskLevelResponse(BaseModel):
    data: Union[DiabeticRiskLevel, None] = None
    status: Union[StatusResponse, None] = None


class DiabeticRiskLevelDefaultResponse(BaseModel):
    data: Union[DiabeticRiskLevelDefault, None] = None
    status: Union[StatusResponse, None] = None


class DiabeticRiskLevelCurrentResponse(BaseModel):
    data: Union[DiabeticRiskLevelCurrentDay, None] = None
    status: Union[StatusResponse, None] = None


class DiabeticRiskLevelHistoryResponse(BaseModel):
    data: List[object] = None
    status: Union[StatusResponse, None] = None


class PopulateRiskLevelResponse(BaseModel):
    status: Union[StatusResponse, None] = None
