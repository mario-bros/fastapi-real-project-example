import datetime, re
from starlette.authentication import (
    AuthenticationBackend,
    AuthenticationError,
)
from starlette.middleware.authentication import (
    AuthenticationMiddleware as BaseAuthenticationMiddleware,
)
from starlette.requests import HTTPConnection, Request
from starlette.responses import JSONResponse
from starlette.types import Receive, Scope, Send
from core.db import session
from core.fastapi.dependencies.auth_handler import decodeJWT

user_id_regex = "\d+"
uuid_regex = "[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\Z"

FULL_ACCESS = "FULL_ACCESS"
RESTRICTED_ACCESS = "RESTRICTED_ACCESS"
PRIVATE_ACCESS = "PRIVATE_ACCESS"
RESTRICTED_ACCESS_METHOD = ["GET", "POST", "PUT"]

PATH_NO_AUTH = {
    "GET": [
        "/bgem/docs",
        "/openapi.json",
    ]
}
PATH_ACCESS_TOKEN = {
    "POST": [
        "/bgem/api/v3/users",
        "/bgem/api/v3/users/refresh_token",
        "/bgem/api/v3/measurement/subscribe",
        "/bgem/api/v3/measurement/unsubscribe",
        "/bgem/api/v3/validate_code",
    ]
}
PATH_ACCESS_TOKEN_AND_JWT_USER = {
    "GET": [
        r"/bgem/api/v3/measurement/" + uuid_regex,
        "/bgem/api/v3/measurement",
        r"/bgem/api/v3/users/" + user_id_regex,
        "/bgem/api/v3/risk_level",
    ],
    "POST": [
        "/bgem/api/v3/analysis",
        "/bgem/api/v3/risk_level/current_day",
        "/bgem/api/v3/risk_level/default",
        "/bgem/api/v3/risk_level",
        "/bgem/api/v3/risk_level/populate_history",
    ],
    "PUT": [
        r"/bgem/api/v3/users/" + user_id_regex,
    ],
}


class OAuthBackend(AuthenticationBackend):
    async def authenticate(self, conn: HTTPConnection, request: Request):
        print(
            "method: %s, path: %s, url: %s"
            % (request.method, request.url.path, request.url)
        )

        for method in PATH_NO_AUTH:
            for path in PATH_NO_AUTH[method]:
                if re.match(method, request.method) and re.match(
                    "^" + path + "$", request.url.path
                ):
                    return True

        accessToken: str = conn.headers.get("access-token")
        if not bool(accessToken):
            return JSONResponse(
                {
                    "status": {
                        "error_code": "AUTH_0001",
                        "message": "You are not authorize to access this resource",
                        "success": False,
                    }
                },
                status_code=401,
            )

        query = (
            "SELECT at.client_key, at.expired_date, at.terminate_date, s.name "
            + "FROM client_key_secret.access_token at, client_key_secret.key_secret ks, client_key_secret.scope s "
            + "WHERE at.client_key = ks.client_key AND ks.scope_id = s.scope_id AND access_token = '"
            + accessToken
            + "'"
        )

        result = await session.execute(query)
        keySecretAccessToken = result.fetchone()

        if not bool(keySecretAccessToken):
            return JSONResponse(
                {
                    "status": {
                        "error_code": "AUTH_0003",
                        "message": "Invalid Access Token",
                        "success": False,
                    }
                },
                status_code=401,
            )

        else:
            accessTokenTerminationDate = keySecretAccessToken[2]
            if (
                bool(accessTokenTerminationDate)
                and accessTokenTerminationDate < datetime.datetime.now()
            ):
                return JSONResponse(
                    {
                        "status": {
                            "error_code": "AUTH_0005",
                            "message": "Terminated Access Token",
                            "success": False,
                        }
                    },
                    status_code=401,
                )

            accessTokenExpiryDate = keySecretAccessToken[1]
            if accessTokenExpiryDate < datetime.datetime.now():
                return JSONResponse(
                    {
                        "status": {
                            "error_code": "AUTH_0004",
                            "message": "Expired Access Token",
                            "success": False,
                        }
                    },
                    status_code=401,
                )

            accessTokenScope = keySecretAccessToken[3]
            if (
                accessTokenScope == RESTRICTED_ACCESS
                and request.method not in RESTRICTED_ACCESS_METHOD
            ):
                return JSONResponse(
                    {
                        "status": {
                            "error_code": "AUTH_0012",
                            "message": "Authorization failed because scope is "
                            + RESTRICTED_ACCESS
                            + " and method is not in "
                            + ",".join(RESTRICTED_ACCESS_METHOD),
                            "success": False,
                        }
                    },
                    status_code=401,
                )

        for method in PATH_ACCESS_TOKEN_AND_JWT_USER:
            for path in PATH_ACCESS_TOKEN_AND_JWT_USER[method]:
                if re.match(method, request.method) and re.match(
                    "^" + path + "$", request.url.path
                ):
                    jwt_user = conn.headers.get("authorization")
                    if not bool(jwt_user):
                        return JSONResponse(
                            {
                                "status": {
                                    "error_code": "AUTH_0002",
                                    "message": "You are not authenticated to access this resource",
                                    "success": False,
                                }
                            },
                            status_code=401,
                        )
                    try:
                        token = jwt_user[7 : len(jwt_user)]
                        decoded_token = decodeJWT(token)
                    except Exception as err:
                        if str(err) == "Signature verification failed":
                            return JSONResponse(
                                {
                                    "status": {
                                        "error_code": "AUTH_0006",
                                        "message": "JWT not valid",
                                        "success": False,
                                    }
                                },
                                status_code=401,
                            )
                        elif str(err) == "Signature has expired":
                            return JSONResponse(
                                {
                                    "status": {
                                        "error_code": "AUTH_0011",
                                        "message": "JWT has expired",
                                        "success": False,
                                    }
                                },
                                status_code=401,
                            )
                        return JSONResponse(
                            {
                                "status": {
                                    "error_code": "AUTH_0010",
                                    "message": str(err),
                                    "success": False,
                                }
                            },
                            status_code=401,
                        )
                    user_info: dict = decoded_token.get("sub")
                    if (
                        "userID" not in user_info
                        or "device_id" not in user_info
                        or "application_id" not in user_info
                    ):
                        return JSONResponse(
                            {
                                "status": {
                                    "error_code": "AUTH_0007",
                                    "message": "User dont't have access",
                                    "success": False,
                                }
                            },
                            status_code=401,
                        )
        return True


class AuthorizationMiddleware(BaseAuthenticationMiddleware):
    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] not in ["http", "websocket"]:
            await self.app(scope, receive, send)
            return

        conn = HTTPConnection(scope)
        request = Request(scope, receive)
        try:
            auth_result = await self.backend.authenticate(conn, request)
        except AuthenticationError as exc:
            response = self.on_error(conn, exc)
            if scope["type"] == "websocket":
                await send({"type": "websocket.close", "code": 1000})
            else:
                await response(scope, receive, send)
            return

        if auth_result == True:
            # scope["auth"], scope["user"] = auth_result
            await self.app(scope, receive, send)
        else:
            return await auth_result(scope, receive, send)
