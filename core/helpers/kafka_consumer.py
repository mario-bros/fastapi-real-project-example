import datetime, logging, json, boto3
from io import StringIO

from core.config import config
from core.db import session
from core.helpers.datetime_helper import DateTimeHelper

from app.bgm.query.bgm import BgmQuery
from app.bgm.function.bgm import FuncBgm
from app.bgm.script import main_v2_4_4_tracker
from app.bgm.enums.bgm import MESSAGE_0

from api.bgm.response.risk_level import DiabeticRiskLevelCurrent, MeasurementData


save_path = config.SAVE_PATH
sessionS3 = boto3.Session(
    aws_access_key_id=config.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY,
)


async def bgm_predict_consumer(msg):
    requestBody = {}
    try:
        logging.info("kafka consume message")
        data = json.loads(msg.value)
        # logging.info({"data to consumer": data})
        # print("data, ", str(data))

        user_id = int(data["userID"])
        start_time = data["start"]
        # logging.info("start_time type =>", start_time.strftime("%Y-%m-%d, %H:%M:%S"))

        end_time = data["end"]
        fasting = data["fasting"]
        within2HrsMeal = data["within2HrsMeal"]
        store_data_measurement = data["store_data_measurement"]
        application_id = data["application_id"]
        logging.info({"application_id, ": application_id})

        start_time = DateTimeHelper.build_datetime_obj(start_time)

        daily_risk = await BgmQuery.query_daily_risk_level_by_date(
            user_id, str(start_time.date())
        )

        prediction_model = data["prediction_model"]
        user_data = await BgmQuery.query_find_user(user_id)
        user_dataframe = FuncBgm.dataframe_user(user_data)
        ppg_dataframe = FuncBgm.dataframe_ppg(data)
        file_save_path = (
            save_path
            + str(user_id)
            + "_"
            + str(store_data_measurement)
            + "_features.csv"
        )

        if prediction_model == config.PREDICTION_MODEL_1:
            result_script = main_v2_4_4_tracker.predict_main(
                ppg_dataframe, user_dataframe
            )

        status_bgm = result_script["bgmPrediction"]["class"]
        logging.info("status_bgm")
        logging.info(status_bgm)
        if (fasting == True and within2HrsMeal == False and not daily_risk) or (
            fasting == False and within2HrsMeal == False and not daily_risk
        ):
            if status_bgm == "Normal" or status_bgm == "Abnormal":
                await BgmQuery.insert_daily_predict(
                    user_id, MESSAGE_0, start_time, str(store_data_measurement)
                )
        daily_risk = await BgmQuery.query_daily_risk_level_by_date(
            user_id, str(start_time.date())
        )
        if daily_risk:
            check_measurement = await BgmQuery.query_find_by_measurement_id(
                daily_risk.measurement_id
            )
            check_measurement = str(check_measurement.fasting)
            if check_measurement == "False" and fasting == True:
                await BgmQuery.update_daily_measurement_id(
                    user_id, str(store_data_measurement), start_time
                )

        # store result features to S3
        features = result_script["bgmPrediction"]["features_df"]
        csv_buffer = StringIO()
        features.to_csv(csv_buffer)
        s3_resource = sessionS3.resource("s3")
        s3_resource.Object("bgem-backend", file_save_path).put(
            Body=csv_buffer.getvalue()
        )

        # logging.info({"result_script, ": result_script["bgmPrediction"]})
        update_measurement_result = await BgmQuery.update_measurement(
            str(store_data_measurement), result_script
        )

        modelNo = update_measurement_result[4]
        bgmClassification = update_measurement_result[5]
        probability = update_measurement_result[6]
        within_2hrs_meal = update_measurement_result[8]
        completed_progress = update_measurement_result[9]

        determine_current_level = await FuncBgm.current_level(user_id, start_time)

        logging.info(daily_risk)
        if (fasting == True and within2HrsMeal == False and daily_risk) or (
            fasting == False and within2HrsMeal == False and daily_risk
        ):
            if status_bgm == "Normal" or status_bgm == "Abnormal":
                await BgmQuery.update_daily_predict(
                    user_id, str(determine_current_level), start_time
                )

        await BgmQuery.insert_ppg(user_id, data, str(store_data_measurement))

        insightDiabeticRiskLvl = await BgmQuery.query_find_risk_level(
            str(determine_current_level)
        )

        logging.info({"advice array, ": json.loads(insightDiabeticRiskLvl.advice)})

        risk_data = DiabeticRiskLevelCurrent(
            current_level=insightDiabeticRiskLvl.level,
            insights=insightDiabeticRiskLvl.description,
            tips=json.loads(insightDiabeticRiskLvl.advice),
            measurement_id=str(store_data_measurement),
            start_time=str(start_time),
            end_time=end_time,
        )
        """
        measurement_data = MeasurementData(
            measurement_id=str(store_data_measurement),
            user_id=user_id,
            start_time=str(start_time),
            end_time=end_time,
            model_no=modelNo,
            bg_classification=bgmClassification,
            probability=probability,
            fasting=fasting,
            within_2hrs_meal=within_2hrs_meal,
            completed_progress=completed_progress,
        )
        """

        requestBody = {
            "data": {
                "risk_data": {
                    "current_level": risk_data.current_level,
                    "tips": risk_data.tips,
                    "insights": risk_data.insights,
                    "measurement_id": risk_data.measurement_id,
                    "start_time": risk_data.start_time,
                    "end_time": risk_data.end_time,
                },
                "measurement_data": {
                    "measurement_id": str(store_data_measurement),
                    "user_id": user_id,
                    "start_time": start_time.time(),
                    "end_time": end_time,
                    "model_no": modelNo,
                    "bg_classification": bgmClassification,
                    "probability": probability,
                    "fasting": fasting,
                    "within_2hrs_meal": within_2hrs_meal,
                    "completed_progress": completed_progress,
                },
            },
            "status": {"message": "Success", "success": True},
            "request_metadata": {"attempts": 1, "sent_at": datetime.datetime.now()},
        }

        requestBodyJson = json.dumps(requestBody, indent=4, sort_keys=True, default=str)

        await BgmQuery.add_measurement_callback_task(
            str(store_data_measurement),
            application_id,
            requestBodyJson,
            0,
            datetime.datetime.now(),
            datetime.datetime.now(),
        )

        # await session.commit()

        logging.info({"requestBodyJson, ": requestBodyJson})
    except Exception as err:
        logging.info("Error bgm_predict_consumer")
        logging.info(err)
        # await session.rollback()
        # logging.info("rollback predict consumer")
    finally:
        await session.close()
