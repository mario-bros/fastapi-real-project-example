from fastapi import APIRouter, Request, Depends, Header
from typing import Union, Optional

from app.bgm.services.bgm import BgmPrediction
from app.bgm.services.client import ClientPrediction
from app.user.schemas import ExceptionResponseSchema

from core.fastapi.dependencies.auth_handler import decodeJWT
from core.fastapi.dependencies.permission import JWTBearer

from api.bgm.request.measurement import SubscribeMeasurementRequest
from api.bgm.response.measurement import (
    MeasurementByDateResponse,
    MeasurementResponse,
    SubscribeMeasurementResponse,
    UnsubscribeMeasurementResponse,
)


measurement_router = APIRouter()


@measurement_router.get(
    "/{measurement_id}",
    response_model=MeasurementResponse,
    responses={"404": {"model": ExceptionResponseSchema}},
    dependencies=[Depends(JWTBearer())],
)
async def get_measurement_data(measurement_id=str):
    result = await BgmPrediction.get_measurement(measurement_id)
    return result


@measurement_router.get(
    "",
    response_model=MeasurementByDateResponse,
    responses={"404": {"model": ExceptionResponseSchema}},
    dependencies=[Depends(JWTBearer())],
)
async def measurement_by_date(
    request: Request,
    startDate: str,
    endDate: Union[str, None] = None,
):
    token = request.headers["authorization"]
    token = token[7 : len(token)]
    response_token = decodeJWT(token)
    userID = response_token["sub"]["userID"]
    result = await BgmPrediction.get_measurement_by_date(userID, startDate, endDate)
    return result


@measurement_router.post(
    "/subscribe",
    response_model=SubscribeMeasurementResponse,
    responses={"500": {"model": SubscribeMeasurementResponse}},
)
async def subscribe_measurement_callback(
    request: SubscribeMeasurementRequest,
    access_token: Optional[str] = Header(convert_underscores=True),
) -> SubscribeMeasurementResponse:
    requestBody = request.dict(exclude_unset=True)
    response = await ClientPrediction.subscribe_measurement(requestBody, access_token)

    return response


@measurement_router.post(
    "/unsubscribe",
    response_model=UnsubscribeMeasurementResponse,
    responses={"404": {"model": UnsubscribeMeasurementResponse}},
)
async def unsubscribe_measurement_callback(
    access_token: Optional[str] = Header(convert_underscores=True),
) -> UnsubscribeMeasurementResponse:
    response = await ClientPrediction.unsubscribe_measurement(access_token)

    return response


@measurement_router.post(
    "/test_callback",
    response_model=UnsubscribeMeasurementResponse,  # response priority
    responses={"404": {"model": UnsubscribeMeasurementResponse}},
)
async def unsubscribe_measurement_callback(
    access_token: Optional[str] = Header(convert_underscores=True),
):
    response = await ClientPrediction.unsubscribe_measurement(access_token)

    return response
