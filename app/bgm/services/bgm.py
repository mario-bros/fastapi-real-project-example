import logging, json, datetime
from api.bgm.response.bgm import (
    KafkaPredictionResponseSchema,
    StatusResponse,
    MeasurementID,
)

from api.bgm.response.measurement import (
    MeasurementData,
    MeasurementResponse,
    MeasurementByDateResponse,
)

from api.bgm.response.risk_level import (
    DiabeticRiskLevelResponse,
    DiabeticRiskLevel,
    DiabeticRiskLevelCurrent,
    DiabeticRiskLevelCurrentResponse,
    DiabeticRiskLevelDefault,
    DiabeticRiskLevelDefaultResponse,
    DiabeticRiskLevelCurrentDay,
    DiabeticRiskLevelHistoryResponse,
    PopulateRiskLevelResponse,
)

from app.bgm.query.bgm import BgmQuery
from app.bgm.function.bgm import FuncBgm
from core.config import config
from core.exceptions import CustomException, NotFoundException
from core.helpers.kafka_producer import kafka_producer
from app.client.services.client import ClientSubscriptionService
from core.helpers.datetime_helper import DateTimeHelper
from app.bgm.enums.bgm import (
    MESSAGE_0,
    DAYS_CALCULATION,
    MESSAGE_1,
    MESSAGE_2,
    MESSAGE_3,
    MESSAGE_4,
    MESSAGE_5,
)

KAFKA_CONFIG = {
    "KAFKA_TOPIC_PREDICTION": config.KAFKA_TOPIC_PREDICTION,
    "KAFKA_TOPIC_PARTITION": config.KAFKA_TOPIC_PARTITION,
    "KAFKA_BOOTSTRAP_SERVERS": config.KAFKA_BOOTSTRAP_SERVERS,
    "KAFKA_SASL_MECHANISM": config.KAFKA_SASL_MECHANISM,
    "KAFKA_SECURITY_PROTOCOL": config.KAFKA_SECURITY_PROTOCOL,
    "KAFKA_SASL_USERNAME": config.KAFKA_SASL_USERNAME,
    "KAFKA_SASL_PASSWORD": config.KAFKA_SASL_PASSWORD,
}

# initialize logger
log = logging.getLogger()
gunicorn_logger = logging.getLogger("gunicorn.error")
log.handlers = gunicorn_logger.handlers
log.setLevel(gunicorn_logger.level)


class BgmPrediction:
    async def predict_bgm(
        request, userID, device_id, application_id
    ) -> KafkaPredictionResponseSchema:
        try:
            print("device_id", device_id)
            print("application_id", application_id)
            logging.info("request_body : ")
            logging.info(request)

            client_subscription_response = (
                await ClientSubscriptionService.prediction_model(
                    application_id, device_id
                )
            )
            if client_subscription_response["success"] == False:
                raise CustomException(message="Client service is down")
            prediction_model = client_subscription_response["prediction_model"]
            print("predict is", prediction_model)

            if prediction_model is None:
                raise NotFoundException(message="user doesn't have prediction model")
            if prediction_model not in [config.PREDICTION_MODEL_1]:
                raise NotFoundException(message="prediction model not found in server")
            start_date = request["start"]

            start_date = DateTimeHelper.build_datetime_obj(start_date)

            store_data_measurement = await BgmQuery.insert_measurement(userID, request)
            print("measurement id when predict", str(store_data_measurement))

            ppgData = request["ppgData"]
            value = {
                "userID": userID,
                "prediction_model": prediction_model,
                "wearableModelNo": request["wearableModelNo"],
                "fasting": request["fasting"],
                "within2HrsMeal": request["within2HrsMeal"],
                "start": request["start"],
                "end": request["end"],
                "ppgData": json.dumps(ppgData),
                "store_data_measurement": str(store_data_measurement),
                "application_id": str(application_id),
            }
            kafka_producer_result = await kafka_producer(
                kafka_config=KAFKA_CONFIG, value=value
            )
            if kafka_producer_result == False:
                resp_status = StatusResponse(
                    message="Kafka Producer Error", success=False
                )
                return KafkaPredictionResponseSchema(
                    data=MeasurementID(measurement_id=""), status=resp_status
                )
            resp_status = StatusResponse(
                message="Success",
                success=True,
            )
            id_measurement = MeasurementID(measurement_id=str(store_data_measurement))
            response = KafkaPredictionResponseSchema(
                data=id_measurement, status=resp_status
            )
            return response
        except Exception as err:
            raise err

    async def get_measurement(
        measurement_id,
    ) -> MeasurementResponse:
        try:
            measurement_data = await BgmQuery.query_find_by_measurement_id(
                measurement_id
            )
            if measurement_data.completed_progress:
                measurement_data = MeasurementData(
                    measurement_id=measurement_id,
                    user_id=measurement_data.user_id,
                    start_time=str(measurement_data.start_time),
                    end_time=str(measurement_data.end_time),
                    model_no=measurement_data.model_no,
                    bg_classification=measurement_data.bg_classification,
                    probability=measurement_data.probability,
                    fasting=measurement_data.fasting,
                    within_2hrs_meal=measurement_data.within_2hrs_meal,
                    completed_progress=measurement_data.completed_progress,
                )
            else:
                measurement_data = MeasurementData(
                    measurement_id=measurement_id,
                    user_id=measurement_data.user_id,
                    start_time=str(measurement_data.start_time),
                    end_time=str(measurement_data.end_time),
                    model_no=measurement_data.model_no,
                    bg_classification=None,
                    probability=None,
                    fasting=measurement_data.fasting,
                    within_2hrs_meal=measurement_data.within_2hrs_meal,
                    completed_progress=measurement_data.completed_progress,
                )
            resp_status = StatusResponse(
                message="Success",
                success=True,
            )
            response = MeasurementResponse(data=measurement_data, status=resp_status)
            return response
        except Exception as err:
            resp_status = StatusResponse(
                message=str(err),
                success=False,
            )
            response = MeasurementResponse(data={}, status=resp_status)
            return response

    async def get_diabetic_risk_level(
        userID,
    ) -> DiabeticRiskLevelResponse:
        try:
            daily_risk_level = await BgmQuery.query_find_daily_risk_level(userID, [1])

            insights_risk_level_data = await BgmQuery.query_find_risk_level(
                daily_risk_level.risk_code
            )
            diabeticResponse = DiabeticRiskLevel(
                current_level=int(insights_risk_level_data.level),
                insights=insights_risk_level_data.description,
                tips=json.loads(insights_risk_level_data.advice),
            )
            resp_status = StatusResponse(
                message="Success",
                success=True,
            )
            response = DiabeticRiskLevelResponse(
                data=diabeticResponse, status=resp_status
            )
            return response
        except Exception as err:
            resp_status = StatusResponse(
                message=str(err),
                success=False,
            )
            response = DiabeticRiskLevelResponse(data=[], status=resp_status)
            return response

    async def get_diabetic_risk_level_current(
        userID,
    ) -> DiabeticRiskLevelCurrentResponse:
        try:
            date = datetime.datetime.now().date()
            check_measurement_history = await FuncBgm.algo_diabetic_risk_level(
                userID, date, 7
            )
            logging.info("check_measurement_history")
            logging.info(check_measurement_history)
            if len(check_measurement_history) < DAYS_CALCULATION:
                insights_risk_level_data_default = await BgmQuery.query_find_risk_level(
                    MESSAGE_0
                )
                measurement_ids = (
                    str(check_measurement_history[0].get("measurement_id"))
                    if len(check_measurement_history) > 0
                    else ""
                )
                startTime = (
                    str(check_measurement_history[0].get("start_time"))
                    if len(check_measurement_history) > 0
                    else ""
                )
                endTime = (
                    str(check_measurement_history[0].get("end_time"))
                    if len(check_measurement_history) > 0
                    else ""
                )

                currentLevel = int(insights_risk_level_data_default.level)
                insights = str(insights_risk_level_data_default.description)
                tips = json.loads(insights_risk_level_data_default.advice)
            else:
                determine_current_level = await FuncBgm.determine_current_level(
                    check_measurement_history
                )

                find_risk_level_by_risk_code = await BgmQuery.query_find_risk_level(
                    determine_current_level
                )

                currentLevel = int(find_risk_level_by_risk_code.level)
                insights = str(find_risk_level_by_risk_code.description)
                tips = json.loads(find_risk_level_by_risk_code.advice)

                if currentLevel == 0:
                    measurement_ids = ""
                    startTime = ""
                    endTime = ""
                else:
                    find_latest_risk_level = (
                        await BgmQuery.query_daily_risk_level_by_user_id(userID)
                    )
                    measurement_id = find_latest_risk_level.measurement_id
                    measurement_data = await BgmQuery.query_find_by_measurement_id(
                        measurement_id
                    )
                    measurement_ids = str(measurement_id)
                    startTime = str(measurement_data.start_time)
                    endTime = str(measurement_data.end_time)

            risk_data = DiabeticRiskLevelCurrent(
                current_level=currentLevel,
                risk_code=determine_current_level,
                insights=insights,
                tips=tips,
                measurement_id=measurement_ids,
                start_time=startTime,
                end_time=endTime,
            )

            latest_measurement = await BgmQuery.query_find_latest_measurement(userID)
            if latest_measurement == None:
                measurement_data = None
            else:
                logging.info(latest_measurement.completed_progress)
                if latest_measurement.completed_progress:
                    measurement_data = MeasurementData(
                        measurement_id=str(latest_measurement.measurement_id),
                        user_id=latest_measurement.user_id,
                        start_time=str(latest_measurement.start_time),
                        end_time=str(latest_measurement.end_time),
                        model_no=latest_measurement.model_no,
                        bg_classification=latest_measurement.bg_classification,
                        probability=latest_measurement.probability,
                        fasting=latest_measurement.fasting,
                        within_2hrs_meal=latest_measurement.within_2hrs_meal,
                        completed_progress=latest_measurement.completed_progress,
                    )
                else:
                    measurement_data = MeasurementData(
                        measurement_id=str(latest_measurement.measurement_id),
                        user_id=latest_measurement.user_id,
                        start_time=str(latest_measurement.start_time),
                        end_time=str(latest_measurement.end_time),
                        model_no=latest_measurement.model_no,
                        bg_classification=None,
                        probability=None,
                        fasting=latest_measurement.fasting,
                        within_2hrs_meal=latest_measurement.within_2hrs_meal,
                        completed_progress=latest_measurement.completed_progress,
                    )
            diabeticResponse = DiabeticRiskLevelCurrentDay(
                risk_data=risk_data, measurement_data=measurement_data
            )
            resp_status = StatusResponse(
                message="Success",
                success=True,
            )
            response = DiabeticRiskLevelCurrentResponse(
                data=diabeticResponse, status=resp_status
            )
            return response
        except Exception as err:
            resp_status = StatusResponse(
                message=str(err),
                success=False,
            )
            response = DiabeticRiskLevelCurrentResponse(data=[], status=resp_status)
            return response

    async def get_diabetic_risk_level_default() -> DiabeticRiskLevelDefaultResponse:
        try:
            insights_risk_level_data = await BgmQuery.query_find_risk_level(MESSAGE_0)
            diabeticResponse = DiabeticRiskLevelDefault(
                default_level=int(insights_risk_level_data.level),
                default_insights=insights_risk_level_data.description,
                default_tips=json.loads(insights_risk_level_data.advice),
            )
            resp_status = StatusResponse(
                message="Success",
                success=True,
            )
            response = DiabeticRiskLevelDefaultResponse(
                data=diabeticResponse, status=resp_status
            )
            return response
        except Exception as err:
            resp_status = StatusResponse(
                message=str(err),
                success=False,
            )
            response = DiabeticRiskLevelDefaultResponse(data=[], status=resp_status)
            return response

    async def get_measurement_by_date(
        userID, start_date, end_date
    ) -> MeasurementByDateResponse:
        try:
            data_response = []
            measurement_data = await BgmQuery.query_find_measurement_by_date(
                userID, start_date, end_date
            )
            resp_status = StatusResponse(
                message="Success",
                success=True,
            )
            for index, value in enumerate(measurement_data):
                resp_data = {
                    "measurement_id": value.measurement_id,
                    "user_id": value.user_id,
                    "start_time": value.start_time,
                    "model_no": value.model_no,
                    "bg_classification": value.bg_classification,
                    "fasting": value.fasting,
                    "completed_progress": value.completed_progress,
                    "end_time": value.end_time,
                    "probability": value.probability,
                    "within_2hrs_meal": value.within_2hrs_meal,
                    "created_at": value.created_at,
                    "updated_at": value.updated_at,
                }
                data_response.append(resp_data)
            response = MeasurementByDateResponse(data=data_response, status=resp_status)
            return response
        except Exception as err:
            resp_status = StatusResponse(
                message=str(err),
                success=False,
            )
            response = MeasurementByDateResponse(data=[], status=resp_status)
            return response

    async def get_history_diabetic_risk_level(
        userID, start_date, end_date
    ) -> DiabeticRiskLevelHistoryResponse:
        try:
            data_response = []
            risk_data = await BgmQuery.query_find_risk_by_date(
                userID, start_date, end_date
            )
            resp_status = StatusResponse(
                message="Success",
                success=True,
            )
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

            response = DiabeticRiskLevelHistoryResponse(
                data=data_response, status=resp_status
            )
            return response
        except Exception as err:
            resp_status = StatusResponse(
                message=str(err),
                success=False,
            )
            response = DiabeticRiskLevelHistoryResponse(data=[], status=resp_status)
            return response

    async def populate_risk_level_no_measurement_old(
        userID,
    ) -> DiabeticRiskLevelHistoryResponse:
        try:
            end_date_format = datetime.datetime.now()

            measurement_all_time = await BgmQuery.get_measurement_all_time(
                userID, end_date_format.date()
            )
            total_measurement_all_time = len(measurement_all_time)

            check_measurement_history = await FuncBgm.algo_diabetic_risk_level(
                userID, (end_date_format - datetime.timedelta(days=2)), 5
            )
            if len(check_measurement_history) < DAYS_CALCULATION:
                if total_measurement_all_time < DAYS_CALCULATION:
                    determine_current_level = None
                else:
                    determine_current_level = MESSAGE_0
            else:
                determine_current_level = await FuncBgm.determine_current_level(
                    check_measurement_history
                )

            latest_risk_data = await BgmQuery.query_find_risk_by_latest(
                userID, (end_date_format - datetime.timedelta(days=1))
            )

            if latest_risk_data == None:
                determine_current_level = None
            elif (end_date_format - datetime.timedelta(days=6)).date() > (
                latest_risk_data.date
            ).date():
                determine_current_level = None

            if determine_current_level != None:
                temp_latest_risk_data = await BgmQuery.query_find_risk_by_latest(
                    userID, end_date_format
                )
                latest_risk_data_date_format = latest_risk_data.date

                daysdiff = (end_date_format - latest_risk_data_date_format).days
                for i in range(daysdiff):
                    risk_date = latest_risk_data_date_format + datetime.timedelta(
                        days=i + 1
                    )
                    if (
                        risk_date.date() == end_date_format.date()
                        and temp_latest_risk_data != None
                        and (temp_latest_risk_data.date).date()
                        == end_date_format.date()
                    ):
                        continue
                    await BgmQuery.insert_daily_predict(
                        userID, determine_current_level, risk_date, None
                    )

            data_response = await FuncBgm.get_risk_level_7_days_ago(userID)
            response = DiabeticRiskLevelHistoryResponse(
                data=data_response,
                status=StatusResponse(
                    message="Success",
                    success=True,
                ),
            )
            return response
        except Exception as err:
            resp_status = StatusResponse(
                message=str(err),
                success=False,
            )
            response = DiabeticRiskLevelHistoryResponse(data=[], status=resp_status)
            return response

    async def validate_code(req_body) -> StatusResponse:
        try:
            find_dc_mode_table = await BgmQuery.query_find_dc_mode()
            if find_dc_mode_table.random_number == req_body["code"]:
                resp_status = StatusResponse(
                    message="Success",
                    success=True,
                )
            else:
                resp_status = StatusResponse(
                    message="Code is invalid",
                    success=False,
                )
            result = {"status": resp_status}
            return result
        except Exception as err:
            resp_status = StatusResponse(
                message=str(err),
                success=False,
            )
            result = {"status": resp_status}
            return result

    async def populate_risk_level_no_measurement(
        userID,
    ) -> DiabeticRiskLevelHistoryResponse:
        try:
            end_date_format = datetime.datetime.now()

            measurement_all_time = await BgmQuery.get_measurement_all_time(
                userID, end_date_format.date()
            )
            total_measurement_all_time = len(measurement_all_time)

            latest_risk_data = await BgmQuery.query_find_risk_by_latest(
                userID, (end_date_format - datetime.timedelta(days=1))
            )
            if (
                total_measurement_all_time >= DAYS_CALCULATION
                and latest_risk_data != None
            ):
                daysdiff = (end_date_format - latest_risk_data.date).days
                for i in range(daysdiff):
                    current_date_format = end_date_format - datetime.timedelta(days=i)
                    measurement_all_time = await BgmQuery.get_measurement_all_time(
                        userID, current_date_format.date()
                    )
                    total_measurement_all_time = len(measurement_all_time)
                    check_measurement_history = await FuncBgm.algo_diabetic_risk_level(
                        userID, (current_date_format - datetime.timedelta(days=2)), 5
                    )
                    if len(check_measurement_history) < DAYS_CALCULATION:
                        if (
                            total_measurement_all_time < DAYS_CALCULATION
                            or (current_date_format - (latest_risk_data.date)).days >= 7
                            or (current_date_format - measurement_all_time[0].date).days
                            >= 7
                        ):
                            determine_current_level = None
                        else:
                            determine_current_level = MESSAGE_0
                    else:
                        determine_current_level = await FuncBgm.determine_current_level(
                            check_measurement_history
                        )

                    latest_date = (
                        current_date_format - datetime.timedelta(days=1)
                        if i == 0
                        else current_date_format
                    )
                    latest_risk_data = await BgmQuery.query_find_risk_by_latest(
                        userID, latest_date
                    )
                    if latest_risk_data != None and determine_current_level != None:
                        temp_latest_risk_data = (
                            await BgmQuery.query_find_risk_by_latest(
                                userID, current_date_format
                            )
                        )
                        if (
                            temp_latest_risk_data == None
                            or (temp_latest_risk_data.date).date()
                            != current_date_format.date()
                        ):
                            await BgmQuery.insert_daily_predict(
                                userID,
                                determine_current_level,
                                current_date_format,
                                None,
                            )

            data_response = await FuncBgm.get_risk_level_7_days_ago(userID)
            response = DiabeticRiskLevelHistoryResponse(
                data=data_response,
                status=StatusResponse(
                    message="Success",
                    success=True,
                ),
            )
            return response

        except Exception as err:
            resp_status = StatusResponse(
                message=str(err),
                success=False,
            )
            response = DiabeticRiskLevelHistoryResponse(data=[], status=resp_status)
            return response
