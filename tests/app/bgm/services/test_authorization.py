import os, logging, requests, json
from pytest import mark
from core.secret_manager.secrets_manager import get_secret

BASE_BGM_ENDPOINT = os.environ["BASE_BGM_ENDPOINT"]
BASE_BGM_MEASUREMENT_ENDPOINT = os.environ["BASE_BGM_MEASUREMENT_ENDPOINT"]
BASE_BGM_RISKLEVEL_ENDPOINT = os.environ["BASE_BGM_RISKLEVEL_ENDPOINT"]
BASE_USER_ENDPOINT = os.environ["BASE_USER_ENDPOINT"]
logging.info({"BASE_BGM_ENDPOINT": BASE_BGM_ENDPOINT})
logging.info({"BASE_BGM_MEASUREMENT_ENDPOINT": BASE_BGM_MEASUREMENT_ENDPOINT})
logging.info({"BASE_BGM_RISKLEVEL_ENDPOINT": BASE_BGM_RISKLEVEL_ENDPOINT})
logging.info({"BASE_USER_ENDPOINT": BASE_USER_ENDPOINT})
uuid_example = "0000aaaa-bbbb-cccc-dddd-0000aaaabbbb"
user_id_example = "3"
jwt_user = json.loads(get_secret(os.environ["AWS_SECRET_UNIT_TEST"]))
PATH_ACCESS_TOKEN_AND_JWT_USER = [
    ["POST", BASE_BGM_ENDPOINT + "/analysis"],
    ["GET", BASE_BGM_MEASUREMENT_ENDPOINT + "/" + uuid_example],
    ["POST", BASE_BGM_RISKLEVEL_ENDPOINT + "/current_day"],
    ["POST", BASE_BGM_RISKLEVEL_ENDPOINT + "/default"],
    ["POST", BASE_BGM_RISKLEVEL_ENDPOINT],
    ["GET", BASE_BGM_MEASUREMENT_ENDPOINT],
    ["GET", BASE_BGM_RISKLEVEL_ENDPOINT],
    ["GET", BASE_USER_ENDPOINT + "/" + user_id_example],
    ["PUT", BASE_USER_ENDPOINT + "/" + user_id_example],
]
PATH_ACCESS_TOKEN = [
    ["POST", BASE_USER_ENDPOINT],
    ["POST", BASE_USER_ENDPOINT + "/refresh_token"],
]
INVALID_ACCESS_TOKEN = "F"


class TestBgm(object):
    @mark.parametrize("path", PATH_ACCESS_TOKEN_AND_JWT_USER + PATH_ACCESS_TOKEN)
    def test_unauthorized(self, path):
        if path[0] == "GET":
            response = requests.get(path[1])
        if path[0] == "POST":
            response = requests.post(path[1])
        if path[0] == "PUT":
            response = requests.put(path[1])
        if path[0] == "DELETE":
            response = requests.delete(path[1])
        response_json: dict = response.json()
        assert response.status_code == 401
        assert response_json["status"]["error_code"] == "AUTH_0001"
        assert (
            response_json["status"]["message"]
            == "You are not authorize to access this resource"
        )
        assert response_json["status"]["success"] == False

    @mark.parametrize("path", PATH_ACCESS_TOKEN_AND_JWT_USER + PATH_ACCESS_TOKEN)
    def test_invalid_access_token(self, path):
        if path[0] == "GET":
            response = requests.get(
                path[1], headers={"access-token": INVALID_ACCESS_TOKEN}
            )
        if path[0] == "POST":
            response = requests.post(
                path[1], headers={"access-token": INVALID_ACCESS_TOKEN}
            )
        if path[0] == "PUT":
            response = requests.put(
                path[1], headers={"access-token": INVALID_ACCESS_TOKEN}
            )
        if path[0] == "DELETE":
            response = requests.delete(
                path[1], headers={"access-token": INVALID_ACCESS_TOKEN}
            )
        response_json: dict = response.json()
        assert response.status_code == 401
        assert response_json["status"]["error_code"] == "AUTH_0003"
        assert response_json["status"]["message"] == "Invalid Access Token"
        assert response_json["status"]["success"] == False

    @mark.parametrize("path", PATH_ACCESS_TOKEN_AND_JWT_USER)
    def test_unauthenticated(self, path, generate_access_token):
        if path[0] == "GET":
            response = requests.get(
                path[1], headers={"access-token": generate_access_token}
            )
        if path[0] == "POST":
            response = requests.post(
                path[1], headers={"access-token": generate_access_token}
            )
        if path[0] == "PUT":
            response = requests.put(
                path[1], headers={"access-token": generate_access_token}
            )
        if path[0] == "DELETE":
            response = requests.delete(
                path[1], headers={"access-token": generate_access_token}
            )
        response_json: dict = response.json()
        assert response.status_code == 401
        assert response_json["status"]["error_code"] == "AUTH_0002"
        assert (
            response_json["status"]["message"]
            == "You are not authenticated to access this resource"
        )
        assert response_json["status"]["success"] == False

    @mark.parametrize("path", PATH_ACCESS_TOKEN_AND_JWT_USER)
    def test_invalid_jwt(self, path, generate_access_token):
        if path[0] == "GET":
            response = requests.get(
                path[1],
                headers={
                    "access-token": generate_access_token,
                    "Authorization": "Bearer " + jwt_user["INVALID_JWT"],
                },
            )
        if path[0] == "POST":
            response = requests.post(
                path[1],
                headers={
                    "access-token": generate_access_token,
                    "Authorization": "Bearer " + jwt_user["INVALID_JWT"],
                },
            )
        if path[0] == "PUT":
            response = requests.put(
                path[1],
                headers={
                    "access-token": generate_access_token,
                    "Authorization": "Bearer " + jwt_user["INVALID_JWT"],
                },
            )
        if path[0] == "DELETE":
            response = requests.delete(
                path[1],
                headers={
                    "access-token": generate_access_token,
                    "Authorization": "Bearer " + jwt_user["INVALID_JWT"],
                },
            )
        response_json: dict = response.json()
        assert response.status_code == 401
        assert response_json["status"]["error_code"] == "AUTH_0006"
        assert response_json["status"]["message"] == "JWT not valid"
        assert response_json["status"]["success"] == False

    @mark.parametrize("path", PATH_ACCESS_TOKEN_AND_JWT_USER)
    def test_expired_jwt(self, path, generate_access_token):
        if path[0] == "GET":
            response = requests.get(
                path[1],
                headers={
                    "access-token": generate_access_token,
                    "Authorization": "Bearer " + jwt_user["JWT_USER_EXPIRED"],
                },
            )
        if path[0] == "POST":
            response = requests.post(
                path[1],
                headers={
                    "access-token": generate_access_token,
                    "Authorization": "Bearer " + jwt_user["JWT_USER_EXPIRED"],
                },
            )
        if path[0] == "PUT":
            response = requests.put(
                path[1],
                headers={
                    "access-token": generate_access_token,
                    "Authorization": "Bearer " + jwt_user["JWT_USER_EXPIRED"],
                },
            )
        if path[0] == "DELETE":
            response = requests.delete(
                path[1],
                headers={
                    "access-token": generate_access_token,
                    "Authorization": "Bearer " + jwt_user["JWT_USER_EXPIRED"],
                },
            )
        response_json: dict = response.json()
        assert response.status_code == 401
        assert response_json["status"]["error_code"] == "AUTH_0011"
        assert response_json["status"]["message"] == "JWT has expired"
        assert response_json["status"]["success"] == False

    @mark.parametrize("path", PATH_ACCESS_TOKEN_AND_JWT_USER)
    def test_dont_have_access(self, path, generate_access_token):
        if path[0] == "GET":
            response = requests.get(
                path[1],
                headers={
                    "access-token": generate_access_token,
                    "Authorization": "Bearer " + jwt_user["JWT_USER_V1"],
                },
            )
        if path[0] == "POST":
            response = requests.post(
                path[1],
                headers={
                    "access-token": generate_access_token,
                    "Authorization": "Bearer " + jwt_user["JWT_USER_V1"],
                },
            )
        if path[0] == "PUT":
            response = requests.put(
                path[1],
                headers={
                    "access-token": generate_access_token,
                    "Authorization": "Bearer " + jwt_user["JWT_USER_V1"],
                },
            )
        if path[0] == "DELETE":
            response = requests.delete(
                path[1],
                headers={
                    "access-token": generate_access_token,
                    "Authorization": "Bearer " + jwt_user["JWT_USER_V1"],
                },
            )
        response_json: dict = response.json()
        assert response.status_code == 401
        assert response_json["status"]["error_code"] == "AUTH_0007"
        assert response_json["status"]["message"] == "User dont't have access"
        assert response_json["status"]["success"] == False
