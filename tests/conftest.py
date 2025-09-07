from datetime import datetime, timedelta
from time import sleep
from uuid import uuid4
import os, string, logging, pytest, json, requests
from datetime import datetime, timedelta
from flask import Flask

# from app.bgm.models.bgm import Ppg
from app.bgm.query.bgm import BgmQuery
from core.db.session import set_session_context, reset_session_context, session

# from flask_sqlalchemy import SQLAlchemy


class DeltaDateFormatter(string.Formatter):
    def format_field(self, value, format_spec):
        if isinstance(value, str):
            numbers = [int(s) for s in format_spec.split() if s.isdigit()]
            # logging.info({"numbers array => ": numbers})
            value = (datetime.today() - timedelta(days=numbers[0])).strftime("%Y-%m-%d")

        return super(DeltaDateFormatter, self).format(value, format_spec)


fmt = DeltaDateFormatter()


FIXTURE_DIR = os.path.join(os.path.dirname(os.path.realpath(__file__)), "fixtures")
FIXTURE_DIR_USER = os.path.join(
    os.path.dirname(os.path.realpath(__file__)), "fixtures/user_data"
)
FIXTURE_DIR_BGM = os.path.join(
    os.path.dirname(os.path.realpath(__file__)), "fixtures/request_data"
)
BASE_USER_ENDPOINT = os.environ["BASE_USER_ENDPOINT"]
BASE_CLIENT_ENDPOINT = os.environ["BASE_CLIENT_ENDPOINT"]
BASE_BGM_ENDPOINT = os.environ["BASE_BGM_ENDPOINT"]
logging.info({"BASE_USER_ENDPOINT": BASE_USER_ENDPOINT})
logging.info({"BASE_CLIENT_ENDPOINT": BASE_CLIENT_ENDPOINT})
KAFKA_IMAGE_NAME = "confluentinc/cp-kafka"
ZOOKEEPER_IMAGE_NAME = "confluentinc/cp-zookeeper"
ZOOKEEPER_CLIENT_PORT = 2181
BROKER_PORT = 29092
LOCAL_PORT = 9092
todayDate = datetime.today()
application_id = os.environ["application_id"]
device_id = os.environ["device_id"]
logging.info({"application_id OS ENVIRON": application_id})
logging.info({"device_id OS ENVIRON": device_id})


def pytest_addoption(parser):
    parser.addoption("--user_profile")


@pytest.fixture(scope="module")
def user_profile(request):
    return request.config.getoption("--user_profile")


@pytest.mark.skip(reason="test can only be run in local which has open db connection")
def create_new_user_before_deploy():
    BASE_USER_ENDPOINT_WO_HOST = os.environ["BASE_USER_ENDPOINT_WO_HOST"]

    dataFile = os.path.join(FIXTURE_DIR, "normal_bgm_user_request.json")
    logging.info({"dataFile": dataFile})
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())
    logging.info({"jsonData": jsonData})
    logging.info({"BASE_USER_ENDPOINT_WO_HOST": BASE_USER_ENDPOINT_WO_HOST})

    response = requests.post(BASE_USER_ENDPOINT_WO_HOST, json=jsonData)
    responseJson: dict = response.json()
    logging.info({"responseJson create_new_user": responseJson})
    return responseJson["data"]


@pytest.fixture(scope="module")
def refresh_user_token(generate_access_token):
    jsonData = {
        "user": {"userID": 1000284, "device_id": "e2867ace-3a12-489d-b642-1389e074bd17"}
    }

    # logging.info({"BASE_USER_ENDPOINT ": BASE_USER_ENDPOINT})

    response = requests.post(
        BASE_USER_ENDPOINT + "/refresh_token",
        headers={"access-token": generate_access_token},
        json=jsonData,
    )
    responseJson: dict = response.json()
    responseJson["data"]["userID"] = 1000284
    logging.info({"responseJson refresh token": responseJson})
    return responseJson["data"]


@pytest.fixture(scope="module")
def create_new_user(user_profile, generate_access_token):
    if user_profile == "normal":
        dataFilePath = os.path.join(FIXTURE_DIR, "normal_bgm_user_request.json")
    elif user_profile == "abnormal":
        dataFilePath = os.path.join(FIXTURE_DIR, "abnormal_bgm_user_request.json")
    else:
        dataFilePath = os.path.join(FIXTURE_DIR, "none_bgm_user_request.json")

    logging.info({"how many times the test create_new_user": dataFilePath})
    jsonData = {}
    with open(dataFilePath, "r") as f:
        jsonData = json.loads(f.read())
    jsonData["device_id"] = device_id

    response = requests.post(
        BASE_USER_ENDPOINT,
        json=jsonData,
        headers={"access-token": generate_access_token},
    )
    responseJson: dict = response.json()
    logging.info({"responseJson create_new_user": responseJson})
    return responseJson["data"]


@pytest.fixture(scope="module")
def generate_access_token():
    response_generate_access_key = requests.post(
        BASE_CLIENT_ENDPOINT + "/key-secret",
        json={"application_id": application_id},
    )
    response_generate_access_key_json: dict = response_generate_access_key.json()
    logging.info({"response_generate_access_key ": response_generate_access_key_json})
    client_secret = response_generate_access_key_json["data"].get("client_secret", None)
    if client_secret:
        response_generate_access_token = requests.post(
            BASE_CLIENT_ENDPOINT + "/key-secret/access-token",
            json={
                "client_key": response_generate_access_key_json["data"]["client_key"],
                "client_secret": response_generate_access_key_json["data"][
                    "client_secret"
                ],
            },
        )
        response_generate_access_token_json: dict = (
            response_generate_access_token.json()
        )
        logging.info(
            {"response_generate_access_token_json": response_generate_access_token_json}
        )
    else:
        response_generate_access_token = requests.post(
            BASE_CLIENT_ENDPOINT + "/key-secret/application-access-token",
            json={"application_id": application_id},
        )
        response_generate_access_token_json: dict = (
            response_generate_access_token.json()
        )
        logging.info(
            {"response_generate_access_token_json": response_generate_access_token_json}
        )

    return response_generate_access_token_json["data"]["access_token"]


@pytest.fixture(scope="module")
def user_update_request():
    dataFile = os.path.join(FIXTURE_DIR, "user_update_request.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario1():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S1.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario2():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S2.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario3():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S3.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario4():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S4.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario5():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S5.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario6():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S6.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario7():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S7.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario8():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S8.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario9():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S9.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario10():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S10.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario11():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S11.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario12():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S12.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario13():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S13.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario14():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S14.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario15():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S15.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario16():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S16.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario17():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S17.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario18():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S18.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario19():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S19.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario20():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S20.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
def user_update_request_scenario21():
    dataFile = os.path.join(FIXTURE_DIR_USER, "user_update_request_S21.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    return jsonData


@pytest.fixture(scope="module")
@pytest.mark.skip(reason="test can only be run in local which has open db connection")
def predict_bgm_request_before_deploy(create_new_user_before_deploy):
    logging.info(
        {
            "predict_bgm_request create_new_user_before_deploy": create_new_user_before_deploy
        }
    )
    dataFile = os.path.join(FIXTURE_DIR, "predict_bgm_request.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())
    jsonData["userID"] = int(create_new_user_before_deploy["userID"])
    jsonData["application_id"] = create_new_user_before_deploy["application_id"]
    jsonData["device_id"] = create_new_user_before_deploy["device_id"]
    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request(create_new_user):
    # logging.info({"predict_bgm_request create_new_user": create_new_user})
    dataFile = os.path.join(FIXTURE_DIR, "predict_bgm_request.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())
    jsonData["userID"] = int(create_new_user["userID"])
    # jsonData["application_id"] = create_new_user["application_id"]
    jsonData["device_id"] = create_new_user["device_id"]
    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario_unsubscribe(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_unsubscribe.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]
    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario1(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_1.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario2(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_2.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario3(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_3.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario4(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_4.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario5(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_5.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario6(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_6.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario7(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_7.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario8(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_8.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario9(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_9.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario10(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_10.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario11(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_11.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario12(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_12.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario13(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_13.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario14(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_14.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario15(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_15.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario16(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_16.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.fixture(scope="module")
def predict_bgm_request_scenario17(create_new_user):
    dataFile = os.path.join(FIXTURE_DIR_BGM, "request_scenario_17.json")
    jsonData = {}
    with open(dataFile, "r") as f:
        jsonData = json.loads(f.read())

    for index, value in enumerate(jsonData):
        startFormattedDate = fmt.format(
            jsonData[index]["start"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )
        endFormattedDate = fmt.format(
            jsonData[index]["end"], deltaDate=todayDate.strftime("%Y-%m-%d %H:%M:%S")
        )

        jsonData[index]["start"] = startFormattedDate
        jsonData[index]["end"] = endFormattedDate
        jsonData[index]["userID"] = int(create_new_user["userID"])
        jsonData[index]["device_id"] = create_new_user["device_id"]

    return jsonData


@pytest.mark.asyncio
@pytest.fixture(scope="module")
async def delete_data_test(create_new_user):
    user_id = create_new_user["userID"]
    context = set_session_context(session_id=str(uuid4()))
    await BgmQuery.delete_ppg(user_id)
    sleep(10)
    await BgmQuery.delete_risk_level(user_id)
    await BgmQuery.delete_measurement_by_user_id(user_id)
    await session.remove()
    reset_session_context(context=context)
    return "success"


@pytest.mark.asyncio
@pytest.fixture(scope="module")
async def delete_data_callback_measurement_test(create_new_user):
    KAFKA_CONSUMER_GROUP_PREFIX = os.environ["KAFKA_CONSUMER_GROUP_PREFIX"]
    user_id = create_new_user["userID"]
    context = set_session_context(session_id=str(uuid4()))

    measurements = await BgmQuery.get_measurements_by_user_id(user_id)
    for idx, value in enumerate(measurements):
        # session.expunge_all()
        await session.flush()
        # logging.info({"measurement id to be deleted => ": value.measurement_id})
        await BgmQuery.remove_measurement_callback_task(value.measurement_id)

    group_id = f"client_{KAFKA_CONSUMER_GROUP_PREFIX}-{application_id}"

    await BgmQuery.remove_measurement_consumer(group_id)

    await BgmQuery.delete_ppg(user_id)
    sleep(10)
    await BgmQuery.delete_risk_level(user_id)
    await BgmQuery.delete_measurement_by_user_id(user_id)

    await session.remove()
    reset_session_context(context=context)
    return "success"
