from fastapi import APIRouter, Request, Depends
from typing import Union

from app.bgm.services.bgm import BgmPrediction
from app.user.schemas import ExceptionResponseSchema

from core.fastapi.dependencies.auth_handler import decodeJWT
from core.fastapi.dependencies.permission import JWTBearer

from api.bgm.response.risk_level import (
    DiabeticRiskLevelCurrentResponse,
    DiabeticRiskLevelResponse,
    DiabeticRiskLevelDefaultResponse,
    DiabeticRiskLevelHistoryResponse,
    PopulateRiskLevelResponse,
)


risk_level_router = APIRouter()


@risk_level_router.post(
    "/current_day",
    response_model=DiabeticRiskLevelCurrentResponse,
    responses={"404": {"model": ExceptionResponseSchema}},
    dependencies=[Depends(JWTBearer())],
)
async def diabetic_risk_level_current_day(request: Request):
    token = request.headers["authorization"]
    token = token[7 : len(token)]
    response_token = decodeJWT(token)
    userID = response_token["sub"]["userID"]

    result = await BgmPrediction.get_diabetic_risk_level_current(userID)
    return result


@risk_level_router.post(
    "/default",
    response_model=DiabeticRiskLevelDefaultResponse,
    responses={"404": {"model": ExceptionResponseSchema}},
    dependencies=[Depends(JWTBearer())],
)
async def diabetic_risk_default(request: Request):
    result = await BgmPrediction.get_diabetic_risk_level_default()
    return result


@risk_level_router.post(
    "",
    response_model=DiabeticRiskLevelResponse,
    responses={"404": {"model": ExceptionResponseSchema}},
    dependencies=[Depends(JWTBearer())],
)
async def diabetic_risk_level(request: Request):
    token = request.headers["authorization"]
    token = token[7 : len(token)]
    response_token = decodeJWT(token)
    userID = response_token["sub"]["userID"]

    result = await BgmPrediction.get_diabetic_risk_level(userID)
    return result


@risk_level_router.get(
    "",
    response_model=DiabeticRiskLevelHistoryResponse,
    responses={"404": {"model": ExceptionResponseSchema}},
    dependencies=[Depends(JWTBearer())],
)
async def diabetic_risk_level_history(
    request: Request,
    startDate: str,
    endDate: Union[str, None] = None,
):
    token = request.headers["authorization"]
    token = token[7 : len(token)]
    response_token = decodeJWT(token)
    userID = response_token["sub"]["userID"]
    result = await BgmPrediction.get_history_diabetic_risk_level(
        userID, startDate, endDate
    )
    return result


@risk_level_router.post(
    "/populate_history",
    response_model=DiabeticRiskLevelHistoryResponse,
    responses={"404": {"model": ExceptionResponseSchema}},
    dependencies=[Depends(JWTBearer())],
)
async def populate_risk_level_no_measurement(request: Request):
    token = request.headers["authorization"]
    token = token[7 : len(token)]
    response_token = decodeJWT(token)
    userID = response_token["sub"]["userID"]
    result = await BgmPrediction.populate_risk_level_no_measurement(userID)
    return result
