import os, logging, requests, datetime
from pytest import mark
from core.db.session import session, set_session_context, reset_session_context
from uuid import uuid4
from app.bgm.query.bgm import BgmQuery

BASE_BGM_RISKLEVEL_ENDPOINT = os.environ["BASE_BGM_RISKLEVEL_ENDPOINT"]
logging.info({"BASE_BGM_RISKLEVEL_ENDPOINT": BASE_BGM_RISKLEVEL_ENDPOINT})


def populate_history(user, access_token) -> dict:
    response = requests.post(
        BASE_BGM_RISKLEVEL_ENDPOINT + "/populate_history",
        headers={
            "Authorization": "Bearer " + user["token"],
            "access-token": access_token,
        },
    )
    response_json: dict = response.json()
    return response_json


def expected_date(days: int):
    date = datetime.datetime.now() - datetime.timedelta(days=days)
    return (date).date().strftime("%Y-%m-%dT%H:%M:%S")


class TestHistoryRiskLevel(object):
    @mark.asyncio
    async def test_scenario(self, create_new_user, generate_access_token):
        context = set_session_context(session_id=str(uuid4()))

        user_id = int(create_new_user["userID"])
        now = datetime.datetime.now()
        req_measurement = {
            "start": "2023-03-14 11:00:00",
            "end": "2023-03-14 11:05:00",
            "wearableModelNo": "AX-H210-00",
            "fasting": True,
            "within2HrsMeal": False,
            "bg_classification": None,
        }
        normal_predict = {"bgmPrediction": {"class": "Normal", "prob": 0.2}}
        abnormal_predict = {"bgmPrediction": {"class": "Abnormal", "prob": 0.8}}
        logging.info({"user_id test risk level history": user_id})

        # scenario 1
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 1": response})
        assert len(response["data"]) == 0

        # scenario 2
        enddate1 = now - datetime.timedelta(days=1)
        req_measurement["end"] = enddate1.strftime("%Y-%m-%d %H:%M:%S")
        measure1 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure1, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate1, str(measure1))
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 2": response})
        assert len(response["data"]) == 1
        assert response["data"][0]["risk_level"] == 0
        assert response["data"][0]["date"] == expected_date(1)
        assert response["data"][0]["measurement_id"] == str(measure1)
        await BgmQuery.delete_diabetic_risk(user_id, enddate1.date())
        await BgmQuery.delete_measurement(measure1)

        # scenario 3
        enddate1 = now - datetime.timedelta(days=2)
        req_measurement["end"] = enddate1.strftime("%Y-%m-%d %H:%M:%S")
        measure1 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure1, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate1, str(measure1))
        enddate2 = now - datetime.timedelta(days=1)
        req_measurement["end"] = enddate2.strftime("%Y-%m-%d %H:%M:%S")
        measure2 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure2, abnormal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate2, str(measure2))
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 3": response})
        assert len(response["data"]) == 2
        assert response["data"][0]["risk_level"] == 0
        assert response["data"][0]["date"] == expected_date(1)
        assert response["data"][0]["measurement_id"] == str(measure2)
        assert response["data"][1]["risk_level"] == 0
        assert response["data"][1]["date"] == expected_date(2)
        assert response["data"][1]["measurement_id"] == str(measure1)
        await BgmQuery.delete_diabetic_risk(user_id, enddate2.date())
        await BgmQuery.delete_measurement(measure2)
        await BgmQuery.delete_diabetic_risk(user_id, enddate1.date())
        await BgmQuery.delete_measurement(measure1)

        # scenario 4
        enddate1 = now - datetime.timedelta(days=4)
        req_measurement["end"] = enddate1.strftime("%Y-%m-%d %H:%M:%S")
        measure1 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure1, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate1, str(measure1))
        enddate2 = now - datetime.timedelta(days=1)
        req_measurement["end"] = enddate2.strftime("%Y-%m-%d %H:%M:%S")
        measure2 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure2, abnormal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate2, str(measure2))
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 4": response})
        assert len(response["data"]) == 2
        assert response["data"][0]["risk_level"] == 0
        assert response["data"][0]["date"] == expected_date(1)
        assert response["data"][0]["measurement_id"] == str(measure2)
        assert response["data"][1]["risk_level"] == 0
        assert response["data"][1]["date"] == expected_date(4)
        assert response["data"][1]["measurement_id"] == str(measure1)
        await BgmQuery.delete_diabetic_risk(user_id, enddate2.date())
        await BgmQuery.delete_measurement(measure2)
        await BgmQuery.delete_diabetic_risk(user_id, enddate1.date())
        await BgmQuery.delete_measurement(measure1)

        # scenario 5
        enddate1 = now - datetime.timedelta(days=6)
        req_measurement["end"] = enddate1.strftime("%Y-%m-%d %H:%M:%S")
        measure1 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure1, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate1, str(measure1))
        enddate2 = now - datetime.timedelta(days=4)
        req_measurement["end"] = enddate2.strftime("%Y-%m-%d %H:%M:%S")
        measure2 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure2, abnormal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate2, str(measure2))
        enddate3 = now - datetime.timedelta(days=2)
        req_measurement["end"] = enddate3.strftime("%Y-%m-%d %H:%M:%S")
        measure3 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure3, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK003", enddate3, str(measure3))
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 5": response})
        assert len(response["data"]) == 5
        assert response["data"][0]["risk_level"] == 2
        assert response["data"][0]["date"] == expected_date(0)
        assert response["data"][0]["measurement_id"] == None
        assert response["data"][1]["risk_level"] == 2
        assert response["data"][1]["date"] == expected_date(1)
        assert response["data"][1]["measurement_id"] == None
        assert response["data"][2]["risk_level"] == 2
        assert response["data"][2]["date"] == expected_date(2)
        assert response["data"][2]["measurement_id"] == str(measure3)
        assert response["data"][3]["risk_level"] == 0
        assert response["data"][3]["date"] == expected_date(4)
        assert response["data"][3]["measurement_id"] == str(measure2)
        assert response["data"][4]["risk_level"] == 0
        assert response["data"][4]["date"] == expected_date(6)
        assert response["data"][4]["measurement_id"] == str(measure1)
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=0)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=1)).date()
        )
        await BgmQuery.delete_diabetic_risk(user_id, enddate3.date())
        await BgmQuery.delete_measurement(measure3)
        await BgmQuery.delete_diabetic_risk(user_id, enddate2.date())
        await BgmQuery.delete_measurement(measure2)
        await BgmQuery.delete_diabetic_risk(user_id, enddate1.date())
        await BgmQuery.delete_measurement(measure1)

        # scenario 6
        enddate1 = now - datetime.timedelta(days=8)
        req_measurement["end"] = enddate1.strftime("%Y-%m-%d %H:%M:%S")
        measure1 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure1, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate1, str(measure1))
        enddate2 = now - datetime.timedelta(days=7)
        req_measurement["end"] = enddate2.strftime("%Y-%m-%d %H:%M:%S")
        measure2 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure2, abnormal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate2, str(measure2))
        enddate3 = now - datetime.timedelta(days=6)
        req_measurement["end"] = enddate3.strftime("%Y-%m-%d %H:%M:%S")
        measure3 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure3, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK003", enddate3, str(measure3))
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 6": response})
        assert len(response["data"]) == 7
        assert response["data"][0]["risk_level"] == 0
        assert response["data"][0]["date"] == expected_date(0)
        assert response["data"][0]["measurement_id"] == None
        assert response["data"][1]["risk_level"] == 0
        assert response["data"][1]["date"] == expected_date(1)
        assert response["data"][1]["measurement_id"] == None
        assert response["data"][2]["risk_level"] == 2
        assert response["data"][2]["date"] == expected_date(2)
        assert response["data"][2]["measurement_id"] == None
        assert response["data"][3]["risk_level"] == 2
        assert response["data"][3]["date"] == expected_date(3)
        assert response["data"][3]["measurement_id"] == None
        assert response["data"][4]["risk_level"] == 2
        assert response["data"][4]["date"] == expected_date(4)
        assert response["data"][4]["measurement_id"] == None
        assert response["data"][5]["risk_level"] == 2
        assert response["data"][5]["date"] == expected_date(5)
        assert response["data"][5]["measurement_id"] == None
        assert response["data"][6]["risk_level"] == 2
        assert response["data"][6]["date"] == expected_date(6)
        assert response["data"][6]["measurement_id"] == str(measure3)
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=0)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=1)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=2)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=3)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=4)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=5)).date()
        )
        await BgmQuery.delete_diabetic_risk(user_id, enddate3.date())
        await BgmQuery.delete_measurement(measure3)
        await BgmQuery.delete_diabetic_risk(user_id, enddate2.date())
        await BgmQuery.delete_measurement(measure2)
        await BgmQuery.delete_diabetic_risk(user_id, enddate1.date())
        await BgmQuery.delete_measurement(measure1)

        # scenario 7
        enddate1 = now - datetime.timedelta(days=9)
        req_measurement["end"] = enddate1.strftime("%Y-%m-%d %H:%M:%S")
        measure1 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure1, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate1, str(measure1))
        enddate2 = now - datetime.timedelta(days=8)
        req_measurement["end"] = enddate2.strftime("%Y-%m-%d %H:%M:%S")
        measure2 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure2, abnormal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate2, str(measure2))
        enddate3 = now - datetime.timedelta(days=7)
        req_measurement["end"] = enddate3.strftime("%Y-%m-%d %H:%M:%S")
        measure3 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure3, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK003", enddate3, str(measure3))
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 7": response})
        assert len(response["data"]) == 6
        assert response["data"][0]["risk_level"] == 0
        assert response["data"][0]["date"] == expected_date(1)
        assert response["data"][0]["measurement_id"] == None
        assert response["data"][1]["risk_level"] == 0
        assert response["data"][1]["date"] == expected_date(2)
        assert response["data"][1]["measurement_id"] == None
        assert response["data"][2]["risk_level"] == 2
        assert response["data"][2]["date"] == expected_date(3)
        assert response["data"][2]["measurement_id"] == None
        assert response["data"][3]["risk_level"] == 2
        assert response["data"][3]["date"] == expected_date(4)
        assert response["data"][3]["measurement_id"] == None
        assert response["data"][4]["risk_level"] == 2
        assert response["data"][4]["date"] == expected_date(5)
        assert response["data"][4]["measurement_id"] == None
        assert response["data"][5]["risk_level"] == 2
        assert response["data"][5]["date"] == expected_date(6)
        assert response["data"][5]["measurement_id"] == None
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=1)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=2)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=3)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=4)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=5)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=6)).date()
        )
        await BgmQuery.delete_diabetic_risk(user_id, enddate3.date())
        await BgmQuery.delete_measurement(measure3)
        await BgmQuery.delete_diabetic_risk(user_id, enddate2.date())
        await BgmQuery.delete_measurement(measure2)
        await BgmQuery.delete_diabetic_risk(user_id, enddate1.date())
        await BgmQuery.delete_measurement(measure1)

        # scenario 8
        enddate1 = now - datetime.timedelta(days=11)
        req_measurement["end"] = enddate1.strftime("%Y-%m-%d %H:%M:%S")
        measure1 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure1, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate1, str(measure1))
        enddate2 = now - datetime.timedelta(days=10)
        req_measurement["end"] = enddate2.strftime("%Y-%m-%d %H:%M:%S")
        measure2 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure2, abnormal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate2, str(measure2))
        enddate3 = now - datetime.timedelta(days=9)
        req_measurement["end"] = enddate3.strftime("%Y-%m-%d %H:%M:%S")
        measure3 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure3, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK003", enddate3, str(measure3))
        enddate4 = now - datetime.timedelta(days=2)
        req_measurement["end"] = enddate4.strftime("%Y-%m-%d %H:%M:%S")
        measure4 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure4, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate4, str(measure4))
        enddate5 = now - datetime.timedelta(days=1)
        req_measurement["end"] = enddate5.strftime("%Y-%m-%d %H:%M:%S")
        measure5 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure5, abnormal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate5, str(measure5))
        enddate6 = now - datetime.timedelta(days=0)
        req_measurement["end"] = enddate6.strftime("%Y-%m-%d %H:%M:%S")
        measure6 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure6, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK003", enddate6, str(measure6))
        await BgmQuery.insert_daily_predict(
            user_id, "RISK000", now - datetime.timedelta(days=3), None
        )
        await BgmQuery.insert_daily_predict(
            user_id, "RISK000", now - datetime.timedelta(days=4), None
        )
        await BgmQuery.insert_daily_predict(
            user_id, "RISK003", now - datetime.timedelta(days=5), None
        )
        await BgmQuery.insert_daily_predict(
            user_id, "RISK003", now - datetime.timedelta(days=6), None
        )
        await BgmQuery.insert_daily_predict(
            user_id, "RISK003", now - datetime.timedelta(days=7), None
        )
        await BgmQuery.insert_daily_predict(
            user_id, "RISK003", now - datetime.timedelta(days=8), None
        )
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 8": response})
        assert len(response["data"]) == 7
        assert response["data"][0]["risk_level"] == 2
        assert response["data"][0]["date"] == expected_date(0)
        assert response["data"][0]["measurement_id"] == str(measure6)
        assert response["data"][1]["risk_level"] == 0
        assert response["data"][1]["date"] == expected_date(1)
        assert response["data"][1]["measurement_id"] == str(measure5)
        assert response["data"][2]["risk_level"] == 0
        assert response["data"][2]["date"] == expected_date(2)
        assert response["data"][2]["measurement_id"] == str(measure4)
        assert response["data"][3]["risk_level"] == 0
        assert response["data"][3]["date"] == expected_date(3)
        assert response["data"][3]["measurement_id"] == None
        assert response["data"][4]["risk_level"] == 0
        assert response["data"][4]["date"] == expected_date(4)
        assert response["data"][4]["measurement_id"] == None
        assert response["data"][5]["risk_level"] == 2
        assert response["data"][5]["date"] == expected_date(5)
        assert response["data"][5]["measurement_id"] == None
        assert response["data"][6]["risk_level"] == 2
        assert response["data"][6]["date"] == expected_date(6)
        assert response["data"][6]["measurement_id"] == None
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=3)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=4)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=5)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=6)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=7)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=8)).date()
        )
        await BgmQuery.delete_diabetic_risk(user_id, enddate6.date())
        await BgmQuery.delete_measurement(measure6)
        await BgmQuery.delete_diabetic_risk(user_id, enddate5.date())
        await BgmQuery.delete_measurement(measure5)
        await BgmQuery.delete_diabetic_risk(user_id, enddate4.date())
        await BgmQuery.delete_measurement(measure4)
        await BgmQuery.delete_diabetic_risk(user_id, enddate3.date())
        await BgmQuery.delete_measurement(measure3)
        await BgmQuery.delete_diabetic_risk(user_id, enddate2.date())
        await BgmQuery.delete_measurement(measure2)
        await BgmQuery.delete_diabetic_risk(user_id, enddate1.date())
        await BgmQuery.delete_measurement(measure1)

        # scenario 9
        enddate1 = now - datetime.timedelta(days=15)
        req_measurement["end"] = enddate1.strftime("%Y-%m-%d %H:%M:%S")
        measure1 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure1, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate1, str(measure1))
        enddate2 = now - datetime.timedelta(days=14)
        req_measurement["end"] = enddate2.strftime("%Y-%m-%d %H:%M:%S")
        measure2 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure2, abnormal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate2, str(measure2))
        enddate3 = now - datetime.timedelta(days=13)
        req_measurement["end"] = enddate3.strftime("%Y-%m-%d %H:%M:%S")
        measure3 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure3, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK003", enddate3, str(measure3))
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 9": response})
        assert len(response["data"]) == 0

        # scenario 10
        enddate4 = now - datetime.timedelta(days=0)
        req_measurement["end"] = enddate4.strftime("%Y-%m-%d %H:%M:%S")
        measure4 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure4, abnormal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate4, str(measure4))
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 10": response})
        assert len(response["data"]) == 1
        assert response["data"][0]["risk_level"] == 0
        assert response["data"][0]["date"] == expected_date(0)
        assert response["data"][0]["measurement_id"] == str(measure4)
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=7)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=8)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=9)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=10)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=11)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=12)).date()
        )
        await BgmQuery.delete_diabetic_risk(user_id, enddate4.date())
        await BgmQuery.delete_measurement(measure4)
        await BgmQuery.delete_diabetic_risk(user_id, enddate3.date())
        await BgmQuery.delete_measurement(measure3)
        await BgmQuery.delete_diabetic_risk(user_id, enddate2.date())
        await BgmQuery.delete_measurement(measure2)
        await BgmQuery.delete_diabetic_risk(user_id, enddate1.date())
        await BgmQuery.delete_measurement(measure1)

        # scenario 11
        enddate1 = now - datetime.timedelta(days=3)
        req_measurement["end"] = enddate1.strftime("%Y-%m-%d %H:%M:%S")
        measure1 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure1, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate1, str(measure1))
        enddate2 = now - datetime.timedelta(days=2)
        req_measurement["end"] = enddate2.strftime("%Y-%m-%d %H:%M:%S")
        measure2 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure2, abnormal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate2, str(measure2))
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 11": response})
        assert len(response["data"]) == 2
        assert response["data"][0]["risk_level"] == 0
        assert response["data"][0]["date"] == expected_date(2)
        assert response["data"][0]["measurement_id"] == str(measure2)
        assert response["data"][1]["risk_level"] == 0
        assert response["data"][1]["date"] == expected_date(3)
        assert response["data"][1]["measurement_id"] == str(measure1)

        # scenario 12
        enddate3 = now - datetime.timedelta(days=0)
        req_measurement["end"] = enddate3.strftime("%Y-%m-%d %H:%M:%S")
        measure3 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure3, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK003", enddate3, str(measure3))
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 12": response})
        assert len(response["data"]) == 3
        assert response["data"][0]["risk_level"] == 2
        assert response["data"][0]["date"] == expected_date(0)
        assert response["data"][0]["measurement_id"] == str(measure3)
        assert response["data"][1]["risk_level"] == 0
        assert response["data"][1]["date"] == expected_date(2)
        assert response["data"][1]["measurement_id"] == str(measure2)
        assert response["data"][2]["risk_level"] == 0
        assert response["data"][2]["date"] == expected_date(3)
        assert response["data"][2]["measurement_id"] == str(measure1)
        await BgmQuery.delete_diabetic_risk(user_id, enddate3.date())
        await BgmQuery.delete_measurement(measure3)
        await BgmQuery.delete_diabetic_risk(user_id, enddate2.date())
        await BgmQuery.delete_measurement(measure2)
        await BgmQuery.delete_diabetic_risk(user_id, enddate1.date())
        await BgmQuery.delete_measurement(measure1)

        # scenario 13
        enddate1 = now - datetime.timedelta(days=3)
        req_measurement["end"] = enddate1.strftime("%Y-%m-%d %H:%M:%S")
        measure1 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure1, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate1, str(measure1))
        enddate2 = now - datetime.timedelta(days=2)
        req_measurement["end"] = enddate2.strftime("%Y-%m-%d %H:%M:%S")
        measure2 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure2, abnormal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate2, str(measure2))
        enddate3 = now - datetime.timedelta(days=1)
        req_measurement["end"] = enddate3.strftime("%Y-%m-%d %H:%M:%S")
        measure3 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure3, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK003", enddate3, str(measure3))
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 13": response})
        assert len(response["data"]) == 4
        assert response["data"][0]["risk_level"] == 2
        assert response["data"][0]["date"] == expected_date(0)
        assert response["data"][0]["measurement_id"] == None
        assert response["data"][1]["risk_level"] == 2
        assert response["data"][1]["date"] == expected_date(1)
        assert response["data"][1]["measurement_id"] == str(measure3)
        assert response["data"][2]["risk_level"] == 0
        assert response["data"][2]["date"] == expected_date(2)
        assert response["data"][2]["measurement_id"] == str(measure2)
        assert response["data"][3]["risk_level"] == 0
        assert response["data"][3]["date"] == expected_date(3)
        assert response["data"][3]["measurement_id"] == str(measure1)

        # scenario 14
        enddate4 = now - datetime.timedelta(days=0)
        req_measurement["end"] = enddate4.strftime("%Y-%m-%d %H:%M:%S")
        measure4 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure4, abnormal_predict)
        await BgmQuery.update_daily_measurement_id(user_id, measure4, enddate4)
        await BgmQuery.update_daily_predict(user_id, "RISK004", enddate4)
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 14": response})
        assert len(response["data"]) == 4
        assert response["data"][0]["risk_level"] == 3
        assert response["data"][0]["date"] == expected_date(0)
        assert response["data"][0]["measurement_id"] == str(measure4)
        assert response["data"][1]["risk_level"] == 2
        assert response["data"][1]["date"] == expected_date(1)
        assert response["data"][1]["measurement_id"] == str(measure3)
        assert response["data"][2]["risk_level"] == 0
        assert response["data"][2]["date"] == expected_date(2)
        assert response["data"][2]["measurement_id"] == str(measure2)
        assert response["data"][3]["risk_level"] == 0
        assert response["data"][3]["date"] == expected_date(3)
        assert response["data"][3]["measurement_id"] == str(measure1)
        await BgmQuery.delete_diabetic_risk(user_id, enddate4.date())
        await BgmQuery.delete_measurement(measure4)
        await BgmQuery.delete_diabetic_risk(user_id, enddate3.date())
        await BgmQuery.delete_measurement(measure3)
        await BgmQuery.delete_diabetic_risk(user_id, enddate2.date())
        await BgmQuery.delete_measurement(measure2)
        await BgmQuery.delete_diabetic_risk(user_id, enddate1.date())
        await BgmQuery.delete_measurement(measure1)

        # scenario 15
        enddate1 = now - datetime.timedelta(days=8)
        req_measurement["end"] = enddate1.strftime("%Y-%m-%d %H:%M:%S")
        measure1 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure1, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate1, str(measure1))
        enddate2 = now - datetime.timedelta(days=7)
        req_measurement["end"] = enddate2.strftime("%Y-%m-%d %H:%M:%S")
        measure2 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure2, abnormal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK000", enddate2, str(measure2))
        enddate3 = now - datetime.timedelta(days=4)
        req_measurement["end"] = enddate3.strftime("%Y-%m-%d %H:%M:%S")
        measure3 = await BgmQuery.insert_measurement(user_id, req_measurement)
        await BgmQuery.update_measurement(measure3, normal_predict)
        await BgmQuery.insert_daily_predict(user_id, "RISK003", enddate3, str(measure3))
        response = populate_history(create_new_user, generate_access_token)
        logging.info({"response_json risk level scenario 15": response})
        assert len(response["data"]) == 5
        assert response["data"][0]["risk_level"] == 0
        assert response["data"][0]["date"] == expected_date(0)
        assert response["data"][0]["measurement_id"] == None
        assert response["data"][1]["risk_level"] == 0
        assert response["data"][1]["date"] == expected_date(1)
        assert response["data"][1]["measurement_id"] == None
        assert response["data"][2]["risk_level"] == 2
        assert response["data"][2]["date"] == expected_date(2)
        assert response["data"][2]["measurement_id"] == None
        assert response["data"][3]["risk_level"] == 2
        assert response["data"][3]["date"] == expected_date(3)
        assert response["data"][3]["measurement_id"] == None
        assert response["data"][4]["risk_level"] == 2
        assert response["data"][4]["date"] == expected_date(4)
        assert response["data"][4]["measurement_id"] == str(measure3)
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=0)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=1)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=2)).date()
        )
        await BgmQuery.delete_diabetic_risk(
            user_id, (now - datetime.timedelta(days=3)).date()
        )
        await BgmQuery.delete_diabetic_risk(user_id, enddate3.date())
        await BgmQuery.delete_measurement(measure3)
        await BgmQuery.delete_diabetic_risk(user_id, enddate2.date())
        await BgmQuery.delete_measurement(measure2)
        await BgmQuery.delete_diabetic_risk(user_id, enddate1.date())
        await BgmQuery.delete_measurement(measure1)

        await session.remove()
        reset_session_context(context=context)
