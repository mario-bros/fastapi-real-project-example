# import os, pytest, logging, requests
# from pytest import mark
# from time import sleep
# from datetime import datetime
# from tests.conftest import DeltaDateFormatter


# BASE_BGM_ENDPOINT = os.environ["BASE_BGM_ENDPOINT"]
# BASE_USER_ENDPOINT = os.environ["BASE_USER_ENDPOINT"]
# BASE_BGM_RISKLEVEL_ENDPOINT = os.environ["BASE_BGM_RISKLEVEL_ENDPOINT"]
# uuid_regex = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\Z"
# MEASUREMENT_ID = ""


# class TestBgmMultiple(object):
#     @pytest.mark.asyncio
#     def test_predict_scenario14(
#         self,
#         create_new_user,
#         generate_access_token,
#         user_update_request_scenario14,
#         predict_bgm_request_scenario14,
#     ):
#         fmt = DeltaDateFormatter()
#         todayDate = datetime.today()

#         for index, value in enumerate(predict_bgm_request_scenario14):
#             response_update = requests.put(
#                 BASE_USER_ENDPOINT + "/" + create_new_user["userID"],
#                 json=user_update_request_scenario14[index],
#                 headers={
#                     "Authorization": "Bearer " + create_new_user["token"],
#                     "access-token": generate_access_token,
#                 },
#             )
#             response_json_update: dict = response_update.json()
#             logging.info({"update user": response_json_update})

#             response = requests.post(
#                 BASE_BGM_ENDPOINT,
#                 headers={
#                     "Authorization": "Bearer " + create_new_user["token"],
#                     "access-token": generate_access_token,
#                 },
#                 json=predict_bgm_request_scenario14[index],
#             )
#             response_json: dict = response.json()
#             logging.info({"response_json predict bgm": response_json})
#             sleep(10)

#             if index == 0:
#                 start_end = "{deltaDate:5}"
#                 startFormattedDate = fmt.format(
#                     start_end, deltaDate=todayDate.strftime("%Y-%m-%d")
#                 )
#                 endFormattedDate = fmt.format(
#                     start_end, deltaDate=todayDate.strftime("%Y-%m-%d")
#                 )
#                 response_get_daily_diabetic_risk_level = requests.get(
#                     BASE_BGM_RISKLEVEL_ENDPOINT
#                     + "?startDate="
#                     + startFormattedDate
#                     + "&endDate="
#                     + endFormattedDate
#                     + "",
#                     headers={
#                         "Authorization": "Bearer " + create_new_user["token"],
#                         "access-token": generate_access_token,
#                     },
#                 )
#                 response_get_daily_diabetic_risk_level_json: dict = (
#                     response_get_daily_diabetic_risk_level.json()
#                 )
#                 logging.info(
#                     {"first measurement": response_get_daily_diabetic_risk_level_json}
#                 )

#                 assert (
#                     response_get_daily_diabetic_risk_level_json["status"]["message"]
#                     == "Success"
#                 )
#                 assert (
#                     response_get_daily_diabetic_risk_level_json["status"]["success"]
#                     == True
#                 )
#                 assert len(response_get_daily_diabetic_risk_level_json["data"]) == 1
#                 assert (
#                     response_get_daily_diabetic_risk_level_json["data"][0]["risk_level"]
#                     == 0
#                 )

#             elif index == 1:
#                 start_end = "{deltaDate:5}"
#                 end_time = "{deltaDate:4}"
#                 startFormattedDate = fmt.format(
#                     start_end, deltaDate=todayDate.strftime("%Y-%m-%d")
#                 )
#                 endFormattedDate = fmt.format(
#                     end_time, deltaDate=todayDate.strftime("%Y-%m-%d")
#                 )
#                 response_get_daily_diabetic_risk_level = requests.get(
#                     BASE_BGM_RISKLEVEL_ENDPOINT
#                     + "?startDate="
#                     + startFormattedDate
#                     + "&endDate="
#                     + endFormattedDate
#                     + "",
#                     headers={
#                         "Authorization": "Bearer " + create_new_user["token"],
#                         "access-token": generate_access_token,
#                     },
#                 )
#                 response_get_daily_diabetic_risk_level_json: dict = (
#                     response_get_daily_diabetic_risk_level.json()
#                 )
#                 logging.info(
#                     {"second measurement": response_get_daily_diabetic_risk_level_json}
#                 )

#                 assert (
#                     response_get_daily_diabetic_risk_level_json["status"]["message"]
#                     == "Success"
#                 )
#                 assert (
#                     response_get_daily_diabetic_risk_level_json["status"]["success"]
#                     == True
#                 )
#                 assert len(response_get_daily_diabetic_risk_level_json["data"]) == 2
#                 assert (
#                     response_get_daily_diabetic_risk_level_json["data"][0]["risk_level"]
#                     == 0
#                 )

#             elif index >= 2:
#                 # sleep(10)
#                 # Diabetic Risk Level
#                 response_diabetic_risk_level_current = requests.post(
#                     BASE_BGM_RISKLEVEL_ENDPOINT + "/current_day",
#                     headers={
#                         "Authorization": "Bearer " + create_new_user["token"],
#                         "access-token": generate_access_token,
#                     },
#                 )
#                 logging.info(
#                     {"info current diabetic : ", response_diabetic_risk_level_current}
#                 )
#                 response_diabetic_risk_level_json: dict = (
#                     response_diabetic_risk_level_current.json()
#                 )
#                 logging.info(
#                     {
#                         "response_json diabetic risk level current": response_diabetic_risk_level_json
#                     }
#                 )

#                 assert response_diabetic_risk_level_current.status_code == 200
#                 assert (
#                     response_diabetic_risk_level_json["status"]["message"] == "Success"
#                 )
#                 assert response_diabetic_risk_level_json["status"]["success"] == True
#                 if index == 2:
#                     assert (
#                         response_diabetic_risk_level_json["data"]["risk_data"][
#                             "current_level"
#                         ]
#                         == 1
#                     )
#                 elif index == 3:
#                     assert (
#                         response_diabetic_risk_level_json["data"]["risk_data"][
#                             "current_level"
#                         ]
#                         == 2
#                     )
#                 elif index == 4:
#                     assert (
#                         response_diabetic_risk_level_json["data"]["risk_data"][
#                             "current_level"
#                         ]
#                         == 3
#                     )
