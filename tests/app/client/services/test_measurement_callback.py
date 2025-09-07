import os, logging, requests
from flask import json
from pytest import mark
from time import sleep


BASE_BGM_ENDPOINT = os.environ["BASE_BGM_ENDPOINT"]
BASE_CLIENT_EXTERNAL = os.environ["BASE_CLIENT_EXTERNAL"]
BASE_BGM_MEASUREMENT_ENDPOINT = os.environ["BASE_BGM_MEASUREMENT_ENDPOINT"]
WAITING_MEASUREMENT_PROCESS_IN_SECONDS = int(
    os.environ["WAITING_MEASUREMENT_PROCESS_IN_SECONDS"]
)


class TestMeasurementCallback(object):
    @mark.bgm_test_measurement_callback
    def test_measurement_callback(
        self,
        create_new_user,
        generate_access_token,
        predict_bgm_request_scenario1,
    ):
        # Subscribe the measurement callback
        headers = {
            "Authorization": "Bearer " + create_new_user["token"],
            "access-token": generate_access_token,
        }

        subscribeMeasurementURL = BASE_BGM_MEASUREMENT_ENDPOINT + "/subscribe"

        bodyRequest = {
            "callback_url": BASE_CLIENT_EXTERNAL + "/measurement_callback",
            "callback_headers": [
                {
                    "header_key": "access-token",
                    "header_value": "c2o7PcO9dj44E1sKxgliaX47ilFqncnCf4zJfC9zlwuq1GAOyoPZSjsWHSpsN9S3vQ7PryRtSwttaMonKBD9SWvUOLkZkz5rsF5DzUx5LEjYaCk7jOMhqzycam5s2NzS",
                },
                {"header_key": "auth", "header_value": "auth"},
            ],
        }
        respSubsMeasurement = requests.post(
            subscribeMeasurementURL,
            headers=headers,
            json=bodyRequest,
        )

        response_json: dict = respSubsMeasurement.json()
        logging.info({"subscribe measurement response": response_json})
        sleep(5)

        # Post data to bgm prediction endpoint
        predictionPayload = predict_bgm_request_scenario1[0]
        respPrediction = requests.post(
            BASE_BGM_ENDPOINT + "/analysis", headers=headers, json=predictionPayload
        )
        responseJSON: dict = respPrediction.json()
        logging.info({"prediction measurement id": responseJSON})

        # Wait the callback payload to be received on client side
        sleep(WAITING_MEASUREMENT_PROCESS_IN_SECONDS)

        # Assert callback payload in sqlite on client side
        respGetMeasurement = requests.get(
            BASE_CLIENT_EXTERNAL
            + "/measurement/"
            + responseJSON["data"]["measurement_id"],
        )

        logging.info({"respGetMeasurement ": respGetMeasurement.json()})

        resp = respGetMeasurement.json()
        # respToAssert = json.loads(resp["data"])
        respToAssert = resp["data"]
        logging.info({"get client external response": respToAssert})

        assert respToAssert["measurement_data"]["bg_classification"] == "None"
        assert (
            respToAssert["measurement_data"]["measurement_id"]
            == responseJSON["data"]["measurement_id"]
        )
        assert respToAssert["risk_data"]["current_level"] == 0
        assert respToAssert["measurement_data"]["within_2hrs_meal"] == False
