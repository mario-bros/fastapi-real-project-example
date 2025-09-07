import os
import logging
from pytest import mark
import requests


BASE_USER_ENDPOINT = os.environ["BASE_USER_ENDPOINT"]


class TestUser(object):
    @mark.user_test
    def test_get_created_user(self, create_new_user, generate_access_token):
        logging.info(create_new_user)

        response = requests.get(
            BASE_USER_ENDPOINT + "/" + create_new_user["userID"],
            headers={
                "Authorization": "Bearer " + create_new_user["token"],
                "access-token": generate_access_token,
            },
        )
        response_json: dict = response.json()
        logging.info(response_json)
        assert response.status_code == 200
        assert response_json["status"] == True
        assert response_json["message"] == "User found"

    @mark.user_test
    def test_update_created_user(
        self, create_new_user, user_update_request, generate_access_token
    ):
        logging.info(user_update_request)

        response = requests.put(
            BASE_USER_ENDPOINT + "/" + create_new_user["userID"],
            json=user_update_request,
            headers={
                "Authorization": "Bearer " + create_new_user["token"],
                "access-token": generate_access_token,
            },
        )
        response_json: dict = response.json()
        logging.info(response_json)
        assert response.status_code == 200
        assert response_json["status"] == True
        assert response_json["message"] == "Success"

        response = requests.get(
            BASE_USER_ENDPOINT + "/" + create_new_user["userID"],
            headers={
                "Authorization": "Bearer " + create_new_user["token"],
                "access-token": generate_access_token,
            },
        )
        response_json: dict = response.json()
        logging.info(response_json)
        assert response_json["message"] == "User found"

    @mark.user_test
    def test_created_user_refresh_token(self, create_new_user, generate_access_token):
        refreshTokenData = {}
        refreshTokenData["user"] = {}
        refreshTokenData["user"]["userID"] = create_new_user["userID"]
        refreshTokenData["user"]["device_id"] = create_new_user["device_id"]

        response = requests.post(
            BASE_USER_ENDPOINT + "/refresh_token",
            json=refreshTokenData,
            headers={
                "access-token": generate_access_token,
            },
        )
        response_json: dict = response.json()
        logging.info(response_json)
        assert response.status_code == 200
        assert response_json["status"] == True
