import os, pytest
import logging
from pytest import mark
import requests
from time import sleep


BASE_BGM_ENDPOINT = os.environ["BASE_BGM_ENDPOINT"]
BASE_CLIENT_EXTERNAL = os.environ["BASE_CLIENT_EXTERNAL"]
BASE_BGM_MEASUREMENT_ENDPOINT = os.environ["BASE_BGM_MEASUREMENT_ENDPOINT"]
WAITING_MEASUREMENT_PROCESS_IN_SECONDS = int(
    os.environ["WAITING_MEASUREMENT_PROCESS_IN_SECONDS"]
)


@pytest.mark.asyncio
async def test_unsubscribe_measurement_callback(
    create_new_user,
    generate_access_token,
    predict_bgm_request_scenario_unsubscribe,
    delete_data_callback_measurement_test,
):
    # Unsubscribe the measurement calbback
    headers = {
        "Authorization": "Bearer " + create_new_user["token"],
        "access-token": generate_access_token,
    }

    unsubscribeMeasurementURL = BASE_BGM_MEASUREMENT_ENDPOINT + "/unsubscribe"
    respSubsMeasurement = requests.post(
        unsubscribeMeasurementURL,
        headers=headers,
    )

    response_json: dict = respSubsMeasurement.json()
    logging.info({"unsubscribe measurement response": response_json})

    # Post data to bgm prediction endpoint
    predictionPayload = predict_bgm_request_scenario_unsubscribe[0]
    respPrediction = requests.post(
        BASE_BGM_ENDPOINT + "/analysis", headers=headers, json=predictionPayload
    )
    responseJSON: dict = respPrediction.json()

    # Wait the callback payload to be received on client side
    sleep(WAITING_MEASUREMENT_PROCESS_IN_SECONDS)

    # Assert callback payload in sqlite on client side
    respGetMeasurement = requests.get(
        BASE_CLIENT_EXTERNAL + "/measurement/" + responseJSON["data"]["measurement_id"],
    )

    resp = respGetMeasurement.json()
    respToAssert = resp["data"]

    assert respToAssert == "measurement id not found"

    delete = await delete_data_callback_measurement_test
    logging.info({"delete data callback_measurement_test : ", delete})
