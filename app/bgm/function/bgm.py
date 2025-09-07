import pandas as pd
import numpy as np
import logging
from app.bgm.query.bgm import BgmQuery
from core.helpers.datetime_helper import DateTimeHelper
from app.bgm.enums.bgm import (
    MESSAGE_0,
    MESSAGE_1,
    MESSAGE_2,
    MESSAGE_3,
    MESSAGE_4,
    MESSAGE_5,
    DAYS_CALCULATION,
)
import datetime

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO
)
log = logging.getLogger(__name__)


class FuncBgm:
    def dataframe_user(data_user):
        header = [
            "id",
            "age",
            "gender",
            "weight",
            "height",
            "familyHistory",
            "high_cholesterol",
        ]
        user_data = [
            data_user.id,
            data_user.age,
            data_user.gender,
            data_user.weight,
            data_user.height,
            data_user.family_history,
            data_user.high_cholesterol,
        ]

        user_df = pd.DataFrame(np.array([user_data]), columns=header)
        user_df = user_df.astype(
            {
                "id": "int",
                "age": "int",
                "gender": "str",
                "weight": "float",
                "height": "int",
                "familyHistory": bool,
                "high_cholesterol": bool,
            }
        )

        return user_df

    def dataframe_ppg(data):
        ppgData = data["ppgData"]
        list_ppg = []

        for index, value in enumerate(eval(ppgData)):
            dataPpg = value["ppg"]
            for value2 in dataPpg:
                list_ppg.append(value2)
        ppg_df = pd.DataFrame(list_ppg, columns=["PPG"], index=None)
        return ppg_df

    async def algo_diabetic_risk_level(userID, start_date, days_ago=7):
        bg_classification = []
        risk_data = await BgmQuery.get_data_risk_level_six_days_ago(
            userID, start_date, days_ago
        )
        for index, value in enumerate(risk_data):
            measurement_data = await BgmQuery.query_find_by_measurement_id(
                value.measurement_id
            )
            if (
                measurement_data.bg_classification != "None"
                or measurement_data.bg_classification != None
            ) and len(bg_classification) < DAYS_CALCULATION:
                bg_classification.append(
                    {
                        "status": measurement_data.bg_classification,
                        "measurement_id": measurement_data.measurement_id,
                        "start_time": measurement_data.start_time,
                        "end_time": measurement_data.end_time,
                    }
                )

        return bg_classification

    async def determine_current_level(check_measurement_history):
        current_level = ""
        if len(check_measurement_history) == 3:
            if (
                (check_measurement_history[0].get("status") == "Normal")
                and (check_measurement_history[1].get("status") == "Normal")
                and (check_measurement_history[2].get("status") == "Normal")
            ):
                current_level = MESSAGE_1
            elif (
                (check_measurement_history[0].get("status") == "Abnormal")
                and (check_measurement_history[1].get("status") == "Normal")
                and (check_measurement_history[2].get("status") == "Normal")
            ):
                current_level = MESSAGE_2
            elif (check_measurement_history[2].get("status") == "Normal") and (
                check_measurement_history[1].get("status") == "Abnormal"
            ):
                if check_measurement_history[0].get("status") == "Normal":
                    current_level = MESSAGE_3
                else:
                    current_level = MESSAGE_4
            elif (check_measurement_history[2].get("status") == "Abnormal") and (
                check_measurement_history[1].get("status") == "Normal"
            ):
                if check_measurement_history[0].get("status") == "Normal":
                    current_level = MESSAGE_2
                else:
                    current_level = MESSAGE_4
            elif (check_measurement_history[2].get("status") == "Abnormal") and (
                check_measurement_history[1].get("status") == "Abnormal"
            ):
                if check_measurement_history[0].get("status") == "Normal":
                    current_level = MESSAGE_4
                else:
                    current_level = MESSAGE_5
        else:
            current_level = MESSAGE_0

        return current_level

    async def current_level(user_id, start_date):
        start_date = DateTimeHelper.build_datetime_obj(str(start_date))
        check_measurement_history = await FuncBgm.algo_diabetic_risk_level(
            user_id, start_date.date(), 7
        )

        log.info({"check_measurement_history, ": check_measurement_history})

        determine_current_level = await FuncBgm.determine_current_level(
            check_measurement_history
        )

        return determine_current_level

    async def get_risk_level_7_days_ago(userID):
        end_date_format = datetime.datetime.now()
        start_date_format = end_date_format - datetime.timedelta(days=6)

        end_date = end_date_format.strftime("%Y-%m-%d")
        start_date = start_date_format.strftime("%Y-%m-%d")

        data_response = []
        risk_data = await BgmQuery.query_find_risk_by_date(userID, start_date, end_date)
        for index, value in enumerate(risk_data):
            if value.risk_code == MESSAGE_0:
                value.risk_code = 0
            elif value.risk_code == MESSAGE_1:
                value.risk_code = 1
            elif value.risk_code == MESSAGE_2:
                value.risk_code = 2
            elif value.risk_code == MESSAGE_3:
                value.risk_code = 2
            elif value.risk_code == MESSAGE_4:
                value.risk_code = 3
            elif value.risk_code == MESSAGE_5:
                value.risk_code = 4
            resp_data = {
                "measurement_id": value.measurement_id,
                "date": value.date,
                "updated_at": value.updated_at,
                "risk_level": value.risk_code,
                "created_at": value.created_at,
                "user_id": value.user_id,
            }
            data_response.append(resp_data)

        return data_response
