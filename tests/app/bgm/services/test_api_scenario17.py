import os, pytest, logging, requests, boto3
from pytest import mark
from time import sleep
from datetime import datetime
from tests.conftest import DeltaDateFormatter


BASE_BGM_ENDPOINT = os.environ["BASE_BGM_ENDPOINT"]
BASE_USER_ENDPOINT = os.environ["BASE_USER_ENDPOINT"]
BASE_BGM_RISKLEVEL_ENDPOINT = os.environ["BASE_BGM_RISKLEVEL_ENDPOINT"]
uuid_regex = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\Z"
MEASUREMENT_ID = ""


@pytest.mark.asyncio
async def test_predict_scenario17(
    create_new_user,
    generate_access_token,
    predict_bgm_request_scenario17,
    delete_data_test,
    user_update_request_scenario17,
):
    fmt = DeltaDateFormatter()
    todayDate = datetime.today()

    for index, value in enumerate(predict_bgm_request_scenario17):
        response_update = requests.put(
            BASE_USER_ENDPOINT + "/" + create_new_user["userID"],
            json=user_update_request_scenario17[index],
            headers={
                "Authorization": "Bearer " + create_new_user["token"],
                "access-token": generate_access_token,
            },
        )
        response_json_update: dict = response_update.json()
        logging.info({"update user": response_json_update})

        response = requests.post(
            BASE_BGM_ENDPOINT + "/analysis",
            headers={
                "Authorization": "Bearer " + create_new_user["token"],
                "access-token": generate_access_token,
            },
            json=predict_bgm_request_scenario17[index],
        )
        logging.info({"response : ", response})
        response_json: dict = response.json()
        # logging.info({"response_json predict bgm": response_json})
        sleep(10)
        user_id = create_new_user["userID"]
        measurement_id = response_json["data"]["measurement_id"]
        file_delete_path = (
            "features/" + str(user_id) + "_" + str(measurement_id) + "_features.csv"
        )
        client = boto3.client("s3")
        response_del = client.delete_object(
            Bucket="bgem-backend",
            Key=file_delete_path,
        )

        if index == 0:
            start_end = "{deltaDate:11}"
            startFormattedDate = fmt.format(
                start_end, deltaDate=todayDate.strftime("%Y-%m-%d")
            )
            endFormattedDate = fmt.format(
                start_end, deltaDate=todayDate.strftime("%Y-%m-%d")
            )
            response_get_daily_diabetic_risk_level = requests.get(
                BASE_BGM_RISKLEVEL_ENDPOINT
                + "?startDate="
                + startFormattedDate
                + "&endDate="
                + endFormattedDate
                + "",
                headers={
                    "Authorization": "Bearer " + create_new_user["token"],
                    "access-token": generate_access_token,
                },
            )
            response_get_daily_diabetic_risk_level_json: dict = (
                response_get_daily_diabetic_risk_level.json()
            )
            logging.info(
                {"first measurement": response_get_daily_diabetic_risk_level_json}
            )

            assert (
                response_get_daily_diabetic_risk_level_json["status"]["message"]
                == "Success"
            )
            assert (
                response_get_daily_diabetic_risk_level_json["status"]["success"] == True
            )
            assert len(response_get_daily_diabetic_risk_level_json["data"]) == 1
            assert (
                response_get_daily_diabetic_risk_level_json["data"][0]["risk_level"]
                == 0
            )

        elif index == 1:
            start_end = "{deltaDate:11}"
            end_time = "{deltaDate:10}"
            startFormattedDate = fmt.format(
                start_end, deltaDate=todayDate.strftime("%Y-%m-%d")
            )
            endFormattedDate = fmt.format(
                end_time, deltaDate=todayDate.strftime("%Y-%m-%d")
            )
            response_get_daily_diabetic_risk_level = requests.get(
                BASE_BGM_RISKLEVEL_ENDPOINT
                + "?startDate="
                + startFormattedDate
                + "&endDate="
                + endFormattedDate
                + "",
                headers={
                    "Authorization": "Bearer " + create_new_user["token"],
                    "access-token": generate_access_token,
                },
            )
            response_get_daily_diabetic_risk_level_json: dict = (
                response_get_daily_diabetic_risk_level.json()
            )
            logging.info(
                {"second measurement": response_get_daily_diabetic_risk_level_json}
            )

            assert (
                response_get_daily_diabetic_risk_level_json["status"]["message"]
                == "Success"
            )
            assert (
                response_get_daily_diabetic_risk_level_json["status"]["success"] == True
            )
            assert len(response_get_daily_diabetic_risk_level_json["data"]) == 2
            assert (
                response_get_daily_diabetic_risk_level_json["data"][0]["risk_level"]
                == 0
            )

        if index >= 2:
            completed_measurement = False
            while completed_measurement == False:
                sleep(5)
                # Diabetic Risk Level
                response_diabetic_risk_level_current = requests.post(
                    BASE_BGM_RISKLEVEL_ENDPOINT + "/current_day",
                    headers={
                        "Authorization": "Bearer " + create_new_user["token"],
                        "access-token": generate_access_token,
                    },
                )
                logging.info(
                    {"info current diabetic : ", response_diabetic_risk_level_current}
                )
                response_diabetic_risk_level_json: dict = (
                    response_diabetic_risk_level_current.json()
                )
                if response_diabetic_risk_level_json["data"]["measurement_data"][
                    "completed_progress"
                ]:
                    completed_measurement = True
                    logging.info(
                        {
                            "response_json diabetic risk level current": response_diabetic_risk_level_json
                        }
                    )

                    assert response_diabetic_risk_level_current.status_code == 200
                    assert (
                        response_diabetic_risk_level_json["status"]["message"]
                        == "Success"
                    )
                    assert (
                        response_diabetic_risk_level_json["status"]["success"] == True
                    )
                    if index == 2:
                        assert (
                            response_diabetic_risk_level_json["data"]["risk_data"][
                                "current_level"
                            ]
                            == 0
                        )
                    elif index == 3:
                        assert (
                            response_diabetic_risk_level_json["data"]["risk_data"][
                                "current_level"
                            ]
                            == 0
                        )
                    elif index == 4:
                        assert (
                            response_diabetic_risk_level_json["data"]["risk_data"][
                                "current_level"
                            ]
                            == 3
                        )
                    elif index == 5:
                        assert (
                            response_diabetic_risk_level_json["data"]["risk_data"][
                                "current_level"
                            ]
                            == 4
                        )
    delete = await delete_data_test
    logging.info({"delete data test : ", delete})
