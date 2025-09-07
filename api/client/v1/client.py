from fastapi import APIRouter
from app.user.schemas import ExceptionResponseSchema
from api.client.v1.response.client import PredictionModelResponse
import aiohttp
from core.exceptions import CustomException
from core.config import config

# import requests

client_router = APIRouter()
CLIENT_ADMIN_GET_PRIVILIEGES_EMAIL = config.CLIENT_ADMIN_GET_PRIVILIEGES_EMAIL
CLIENT_ADMIN_GET_PRIVILIEGES_PASSWORD = config.CLIENT_ADMIN_GET_PRIVILIEGES_PASSWORD
CLIENT_ADMIN_LOGIN_URL = config.BASE_URL_CLIENT_SERVICE + "admin/login"
CLIENT_SUBSCRIPTION_LIST_URL = config.BASE_URL_CLIENT_SERVICE + "subscribe"


@client_router.get(
    "/application/{application_id}/device/{device_id}",
    response_model=PredictionModelResponse,
    responses={"400": {"model": ExceptionResponseSchema}},
)
async def prediction_model(application_id: str, device_id: str):
    reqbody = {
        "email": CLIENT_ADMIN_GET_PRIVILIEGES_EMAIL,
        "password": CLIENT_ADMIN_GET_PRIVILIEGES_PASSWORD,
    }
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                CLIENT_ADMIN_LOGIN_URL,
                json=reqbody,
            ) as response_admin_login:
                response_admin_login_dict = await response_admin_login.json()
                token = response_admin_login_dict["data"]["token"]
            async with session.get(
                CLIENT_SUBSCRIPTION_LIST_URL
                + "?application_id="
                + application_id
                + "&device_id="
                + device_id,
                headers={"Authorization": "Bearer " + token},
            ) as response_subscription_list:
                response_subscription_list_dict = (
                    await response_subscription_list.json()
                )
                return {
                    "status": response_subscription_list_dict["status"]["success"],
                    "message": response_subscription_list_dict["status"]["message"],
                    "data": {
                        "prediction_model": response_subscription_list_dict["data"][
                            "subscription"
                        ][0]["prediction_model"]
                    }
                    if len(response_subscription_list_dict["data"]["subscription"]) > 0
                    else None,
                }
    except aiohttp.ClientConnectorError as clientErr:
        raise CustomException(message="Client service is down")

    # response = requests.post(
    #     "https://insights-dev.actxa.com/client-subscription/api/v1/admin/login",
    #     json=reqbody,
    # )
    # token = response.json()["data"]["token"]

    # response2 = requests.get(
    #     "https://insights-dev.actxa.com/client-subscription/api/v1/device/" + device_id,
    #     headers={"Authorization": "Bearer " + token},
    # )
    # return {
    #     "device_id": response2.json()["data"]["device_id"],
    #     "device_name": response2.json()["data"]["device_name"],
    #     "model_no": response2.json()["data"]["model_no"],
    #     "prediction_model": response2.json()["data"]["prediction_model"],
    # }
