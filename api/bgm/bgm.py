from fastapi import APIRouter, Request, Depends

from app.bgm.services.bgm import BgmPrediction
from app.user.schemas import ExceptionResponseSchema

from core.fastapi.dependencies.auth_handler import decodeJWT
from core.fastapi.dependencies.permission import JWTBearer

from api.bgm.response.bgm import KafkaPredictionResponseSchema

bgm_router = APIRouter()


@bgm_router.post(
    "/analysis",
    response_model=KafkaPredictionResponseSchema,
    responses={"404": {"model": ExceptionResponseSchema}},
    dependencies=[Depends(JWTBearer())],
)
async def predict_bgm(request: Request):
    token = request.headers["authorization"]
    token = token[7 : len(token)]
    req_body = await request.json()
    response_token = decodeJWT(token)
    userID = response_token["sub"]["userID"]
    device_id = response_token["sub"]["device_id"]
    application_id = response_token["sub"]["application_id"]

    result = await BgmPrediction.predict_bgm(
        req_body, userID, device_id, application_id
    )
    return result


@bgm_router.post("/validate_code")
async def validate_code(request: Request):
    req_body = await request.json()
    result = await BgmPrediction.validate_code(req_body)
    return result
