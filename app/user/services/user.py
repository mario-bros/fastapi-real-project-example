from sqlalchemy import select, and_
from fastapi import Request, HTTPException

from app.user.models import User
from app.user.schemas.user import LoginResponseSchema, TestKafkaResponseSchema
from api.user.v3.response.user import (
    UserResponseSchema,
    CreateUserResponseSchema,
    UpdateUserResponse,
    RefreshTokenResponse,
)
from core.db import session
from core.exceptions import UserNotFoundException
from core.utils.token_helper import TokenHelper

from aiokafka import AIOKafkaProducer
from aiokafka.helpers import create_ssl_context
import asyncio, json, logging
import aiohttp
from core.exceptions.base import CustomException
from core.config import config

KAFKA_TOPIC_PREDICTION = config.KAFKA_TOPIC_PREDICTION
KAFKA_BOOTSTRAP_SERVERS = config.KAFKA_BOOTSTRAP_SERVERS
KAFKA_SASL_MECHANISM = config.KAFKA_SASL_MECHANISM
KAFKA_SECURITY_PROTOCOL = config.KAFKA_SECURITY_PROTOCOL
KAFKA_SASL_USERNAME = config.KAFKA_SASL_USERNAME
KAFKA_SASL_PASSWORD = config.KAFKA_SASL_PASSWORD
# initialize logger
logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO
)
log = logging.getLogger(__name__)


class UserService:
    def __init__(self):
        self.BASE_URL_USER_SERVICE = config.BASE_URL_USER_SERVICE

    async def get_user(
        self, user_id: int, Authorization: str, access_token: str
    ) -> UserResponseSchema:
        URL = self.BASE_URL_USER_SERVICE + str(user_id)
        resp = jsonResp = {}
        headers = {"Authorization": Authorization, "access-token": access_token}
        responseStatus = 200

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(URL, headers=headers) as response:
                    responseStatus = response.status
                    jsonResp = await response.json()

                    log.info("-- response content-type from remote API")
                    log.info(response.headers["content-type"])

                    log.info("-- responseStatus")
                    log.info(responseStatus)

                    """
                    html = await response.text()
                    print("Body:", html[:150], "...")
                    print("Body:", html)
                    """

            log.info("-- response from remote API")
            log.info(jsonResp)
            if responseStatus == 200:
                # success return from user-service
                resp["data"] = jsonResp["data"]
                resp["status"] = True
                resp["message"] = "User found"
            else:
                # failed return from user-service
                resp["data"] = {}
                resp["status"] = False
                resp["message"] = "User not found"

            response = UserResponseSchema(
                data=resp["data"], status=resp["status"], message=resp["message"]
            )

            return response
        except aiohttp.ClientConnectorError as clientErr:
            log.info({"-- ClientConnectorError": clientErr})
            raise CustomException(message="User service is down")

        except aiohttp.ContentTypeError as clientErr:
            log.info({"-- ContentTypeError": clientErr})
            raise CustomException(message="Internal error from User-service")

    async def create_user(self, request, access_token: str) -> CreateUserResponseSchema:
        requestBody = request.dict(exclude_unset=True)
        URL = self.BASE_URL_USER_SERVICE + "authorise"
        jsonResp = {}
        headers = {"access-token": access_token}
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    URL, json=requestBody, headers=headers
                ) as response:
                    jsonResp = await response.json()
                    print("Json:", jsonResp)

            if "data" in jsonResp:
                # success return from user-service
                response = CreateUserResponseSchema(
                    data=jsonResp["data"],
                )
            else:
                # failed return from user-service
                response = CreateUserResponseSchema(
                    message=jsonResp["status"]["message"],
                )

            return response
        except aiohttp.ClientConnectorError as clientErr:
            raise CustomException(message="User service is down")
        except aiohttp.ContentTypeError:
            raise CustomException(message="User service is down")

    async def update_user(
        self, user_id, request, Authorization, access_token: str
    ) -> UpdateUserResponse:
        requestBody = request.dict(exclude_unset=True)
        URL = self.BASE_URL_USER_SERVICE + str(user_id)
        jsonResp = {}
        headers = {"Authorization": Authorization, "access-token": access_token}

        try:
            async with aiohttp.ClientSession() as session:
                async with session.put(
                    URL, json=requestBody, headers=headers
                ) as response:
                    jsonResp = await response.json()
                    print("Json:", jsonResp)

            if "status" in jsonResp and "success" in jsonResp["status"]:
                # either success or failed return from user-service
                response = UpdateUserResponse(
                    status=jsonResp["status"]["success"],
                    message=jsonResp["status"]["message"],
                )

            return response
        except aiohttp.ClientConnectorError as clientErr:
            raise CustomException(message="User service is down")
        except aiohttp.ContentTypeError:
            raise CustomException(message="User service is down")

    async def refresh_token(self, request, access_token) -> RefreshTokenResponse:
        requestBody = request.dict()
        URL = self.BASE_URL_USER_SERVICE + "refreshToken"
        jsonResp = {}
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    URL, json=requestBody, headers={"access-token": access_token}
                ) as response:
                    jsonResp = await response.json()
                    print("Json:", jsonResp)

            if "data" in jsonResp:
                # success return from user-service
                response = RefreshTokenResponse(
                    status=True,
                    data=jsonResp["data"],
                )
            else:
                # failed return from user-service
                response = RefreshTokenResponse(
                    status=False,
                    message=jsonResp["status"]["message"],
                )

            return response
        except aiohttp.ClientConnectorError as clientErr:
            raise CustomException(message="User service is down")
        except aiohttp.ContentTypeError:
            raise CustomException(message="User service is down")

    async def is_admin(self, user_id: int) -> bool:
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalars().first()
        if not user:
            return False

        if user.is_admin is False:
            return False

        return True

    async def test_kafka(
        self,
        ppgData: str,
        appID: str,
        userId: int,
        startTime: str,
        endTime: str,
        prediction: str,
        wearableModelNo: str,
        fasting: str,
        within2HrsMeal: str,
        callbackURL: str,
        isSubscribed: bool,
    ) -> TestKafkaResponseSchema:
        log.info(self)
        # do kafka producer logic
        loop = asyncio.get_event_loop()
        aioproducer = AIOKafkaProducer(
            loop=loop,
            bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
            sasl_mechanism=KAFKA_SASL_MECHANISM,
            security_protocol=KAFKA_SECURITY_PROTOCOL,
            sasl_plain_username=KAFKA_SASL_USERNAME,
            sasl_plain_password=KAFKA_SASL_PASSWORD,
            ssl_context=create_ssl_context(),
        )
        await aioproducer.start()
        value = {
            "ppgData": ppgData,
            "appID": appID,
            "userId": userId,
            "startTime": startTime,
            "endTime": endTime,
            "prediction": prediction,
            "wearableModelNo": wearableModelNo,
            "fasting": fasting,
            "within2HrsMeal": within2HrsMeal,
            "callbackURL": callbackURL,
            "isSubscribed": isSubscribed,
        }
        log.info({"Sending message with value:": value})
        value_json = json.dumps(value).encode("utf-8")
        # await aioproducer.send_and_wait(KAFKA_TOPIC_PREDICTION, value_json)
        await aioproducer.send(KAFKA_TOPIC_PREDICTION, value_json)
        await aioproducer.stop()

        response = TestKafkaResponseSchema(message="success")
        return response
