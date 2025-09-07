# import os, pytest, re
# import logging
# from pytest import mark
# import requests
# from time import sleep

# BASE_BGM_ENDPOINT = os.environ["BASE_BGM_ENDPOINT"]
# BASE_BGM_MEASUREMENT_ENDPOINT = os.environ["BASE_BGM_MEASUREMENT_ENDPOINT"]
# logging.info({"BASE_BGM_ENDPOINT": BASE_BGM_ENDPOINT})
# logging.info({"BASE_BGM_MEASUREMENT_ENDPOINT": BASE_BGM_MEASUREMENT_ENDPOINT})
# uuid_regex = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\Z"
# MEASUREMENT_ID = ""


# class TestBgm(object):
#     @mark.bgm_test
#     def test_predict(self, create_new_user, generate_access_token, predict_bgm_request):
#         logging.info({"create_new_user": create_new_user})
#         # logging.info({"predict_bgm_request": predict_bgm_request})
#         response = requests.post(
#             BASE_BGM_ENDPOINT,
#             headers={
#                 "Authorization": "Bearer " + create_new_user["token"],
#                 "access-token": generate_access_token,
#             },
#             json=predict_bgm_request,
#         )
#         response_json: dict = response.json()
#         logging.info({"response_json predict bgm": response_json})
#         MEASUREMENT_ID = str(response_json["data"]["measurement_id"])
#         logging.info({"MEASUREMENT_ID predict bgm": MEASUREMENT_ID})
#         assert response.status_code == 200
#         assert re.match(uuid_regex, str(response_json["data"]["measurement_id"]))
#         assert response_json["status"]["message"] == "Success"
#         assert response_json["status"]["success"] == True

#         measurement_completed = False
#         while measurement_completed == False:
#             sleep(5)
#             response_get_measurement = requests.get(
#                 BASE_BGM_MEASUREMENT_ENDPOINT + "/" + MEASUREMENT_ID,
#                 headers={
#                     "Authorization": "Bearer " + create_new_user["token"],
#                     "access-token": generate_access_token,
#                 },
#             )
#             response_get_measurement_json: dict = response_get_measurement.json()
#             logging.info(
#                 {"response_json get measurement": response_get_measurement_json}
#             )
#             if response_get_measurement_json["data"]["completed_progress"] == True:
#                 measurement_completed = True
#                 assert response_get_measurement.status_code == 200
#                 assert response_get_measurement_json["status"]["message"] == "Success"
#                 assert response_get_measurement_json["status"]["success"] == True
#                 assert (
#                     response_get_measurement_json["data"]["measurement_id"]
#                     == MEASUREMENT_ID
#                 )
#                 assert str(response_get_measurement_json["data"]["user_id"]) == str(
#                     create_new_user["userID"]
#                 )
#                 assert (
#                     response_get_measurement_json["data"]["start_time"]
#                     == predict_bgm_request["start"]
#                 )
#                 assert (
#                     response_get_measurement_json["data"]["end_time"]
#                     == predict_bgm_request["end"]
#                 )
#                 assert (
#                     response_get_measurement_json["data"]["model_no"]
#                     == predict_bgm_request["wearableModelNo"]
#                 )
#                 assert re.match(
#                     r"None|Normal|Abnormal",
#                     response_get_measurement_json["data"]["bg_classification"],
#                 )
#                 assert re.match(
#                     r"^-?[0-9]\d*(\.\d+)?$",
#                     str(response_get_measurement_json["data"]["probability"]),
#                 )
#                 assert (
#                     response_get_measurement_json["data"]["fasting"]
#                     == predict_bgm_request["fasting"]
#                 )
#                 assert (
#                     response_get_measurement_json["data"]["within_2hrs_meal"]
#                     == predict_bgm_request["within2HrsMeal"]
#                 )
