import aiohttp, json
from core.config import config
from core.secret_manager.secrets_manager import get_secret


class ClientSubscriptionService:
    async def prediction_model(application_id: str, device_id: str):
        CLIENT_ADMIN_GET_PRIVILIEGES_EMAIL = config.CLIENT_ADMIN_GET_PRIVILIEGES_EMAIL
        CLIENT_ADMIN_GET_PRIVILIEGES_PASSWORD = (
            config.CLIENT_ADMIN_GET_PRIVILIEGES_PASSWORD
        )
        CLIENT_ADMIN_LOGIN_URL = config.BASE_URL_CLIENT_SERVICE + "admin/login"
        CLIENT_SUBSCRIPTION_LIST_URL = config.BASE_URL_CLIENT_SERVICE + "subscribe"

        try:
            token = ""
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    CLIENT_ADMIN_LOGIN_URL,
                    json={
                        "email": CLIENT_ADMIN_GET_PRIVILIEGES_EMAIL,
                        "password": CLIENT_ADMIN_GET_PRIVILIEGES_PASSWORD,
                    },
                    headers={
                        "X-API-KEY": json.loads(get_secret(config.AWS_SECRET_AUTH))[
                            "X-API-KEY"
                        ]
                    },
                ) as response_admin_login:
                    if response_admin_login.status == 200:
                        response_admin_login_dict = await response_admin_login.json()
                        token = response_admin_login_dict["data"]["token"]
                    else:
                        html = await response_admin_login.text()
                        print("Body:", html[:150], "...")

                async with session.get(
                    CLIENT_SUBSCRIPTION_LIST_URL
                    + "?application_id="
                    + application_id
                    + "&device_id="
                    + device_id,
                    headers={
                        "Authorization": "Bearer " + token,
                        "X-API-KEY": json.loads(get_secret(config.AWS_SECRET_AUTH))[
                            "X-API-KEY"
                        ],
                    },
                ) as response_subscription_list:
                    response_subscription_list_dict = (
                        await response_subscription_list.json()
                    )
                    prediction_model = (
                        response_subscription_list_dict["data"]["subscription"][0][
                            "prediction_model"
                        ]
                        if len(response_subscription_list_dict["data"]["subscription"])
                        > 0
                        else None
                    )
            return {"success": True, "prediction_model": prediction_model}
        except aiohttp.ClientConnectorError:
            return {"success": False, "message": "Client service is down"}
        except aiohttp.ContentTypeError:
            return {"success": False, "message": "Client service is down"}
