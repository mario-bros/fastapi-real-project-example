import logging
from app.user.models import User
from app.bgm.models.bgm import (
    Measurement,
    Ppg,
    Insights_diabetic_risk,
    Daily_diabetic_risk_level,
    MeasurementCallbackTask,
    MeasurementCallbackConsumer,
    AccesToken,
    KeySecret,
    Dc_mode,
)
from sqlalchemy import select, update, delete, cast, String, text
from core.db import session
from core.helpers.datetime_helper import DateTimeHelper
from datetime import datetime, timedelta


logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO
)
log = logging.getLogger(__name__)


class BgmQuery:
    async def query_find_user(user_id):
        query = select(User).where(User.id == user_id)

        result = await session.execute(query)
        result_user = result.scalars().first()

        return result_user

    async def get_data_risk_level_six_days_ago(user_id, req_date, days_ago=7):
        interval_days = req_date - timedelta(days=days_ago)

        query = (
            select(Daily_diabetic_risk_level)
            .order_by(Daily_diabetic_risk_level.created_at.desc())
            .where(
                Daily_diabetic_risk_level.measurement_id != None,
                Daily_diabetic_risk_level.user_id == user_id,
                Daily_diabetic_risk_level.date > interval_days,
                Daily_diabetic_risk_level.date < req_date + timedelta(days=1),
            )
        )

        result = await session.execute(query)
        result = result.scalars().all()

        return result

    async def get_measurement_all_time(user_id, end_date):
        query = (
            select(Daily_diabetic_risk_level)
            .order_by(Daily_diabetic_risk_level.date.desc())
            .where(
                Daily_diabetic_risk_level.measurement_id != None,
                Daily_diabetic_risk_level.user_id == user_id,
                Daily_diabetic_risk_level.date < end_date,
            )
        )

        result = await session.execute(query)
        result_measurement = result.scalars().all()

        return result_measurement

    async def get_measurements_by_user_id(user_id):
        query = select(Measurement).where(
            Daily_diabetic_risk_level.user_id == int(user_id),
        )

        result = await session.execute(query)
        result = result.scalars().all()

        return result

    async def query_find_by_measurement_id(measurement_id):
        query = select(Measurement).where(Measurement.measurement_id == measurement_id)

        result = await session.execute(query)
        result_measurement = result.scalars().first()

        return result_measurement

    async def query_find_measurement_by_date(userID, start_date, end_date):
        start_dates = datetime.strptime(start_date, "%Y-%m-%d")
        if not end_date:
            end_date = start_date
        end_dates = datetime.strptime(end_date, "%Y-%m-%d")
        end_dates = end_dates + timedelta(days=1)
        query = (
            select(Measurement)
            .order_by(Measurement.created_at.asc())
            .where(
                Measurement.user_id == userID,
                Measurement.start_time >= start_dates,
                Measurement.start_time <= end_dates,
            )
        )
        result = await session.execute(query)
        result_measurement_by_date = result.scalars().all()

        return result_measurement_by_date

    async def query_find_latest_measurement(user_id):
        query = (
            select(Measurement)
            .order_by(Measurement.created_at.desc())
            .where(Measurement.user_id == user_id)
        )

        result = await session.execute(query)
        result_measurement = result.scalars().first()

        return result_measurement

    async def query_find_risk_level(risk_code_level):
        query = select(Insights_diabetic_risk).where(
            Insights_diabetic_risk.risk_code == risk_code_level,
        )

        result = await session.execute(query)
        result_risk_level = result.scalars().first()

        return result_risk_level

    async def query_find_daily_risk_level(user_id, check_measurement_history):
        if len(check_measurement_history) == 1 or len(check_measurement_history) == 0:
            query = (
                select(Daily_diabetic_risk_level)
                .order_by(Daily_diabetic_risk_level.date.desc())
                .where(
                    Daily_diabetic_risk_level.measurement_id != None,
                    Daily_diabetic_risk_level.user_id == user_id,
                )
            )
        else:
            query = (
                select(Daily_diabetic_risk_level)
                .order_by(Daily_diabetic_risk_level.date.desc())
                .where(
                    Daily_diabetic_risk_level.measurement_id != None,
                    Daily_diabetic_risk_level.user_id == user_id,
                )
                .offset(1)
            )

        result = await session.execute(query)
        result_daily_risk_level = result.scalars().first()
        return result_daily_risk_level

    async def query_daily_risk_level_by_date(user_id, start_date):
        start_date = f"%{start_date}%"
        query = select(Daily_diabetic_risk_level).where(
            Daily_diabetic_risk_level.user_id == user_id,
            cast(Daily_diabetic_risk_level.date, String).like(start_date),
        )

        result = await session.execute(query)
        result_daily_risk_level_by_date = result.scalars().first()
        return result_daily_risk_level_by_date

    async def query_daily_risk_level_by_user_id(user_id):
        query = (
            select(Daily_diabetic_risk_level)
            .order_by(Daily_diabetic_risk_level.date.desc())
            .where(
                Daily_diabetic_risk_level.measurement_id != None,
                Daily_diabetic_risk_level.user_id == user_id,
            )
        )

        result = await session.execute(query)
        result_daily_risk_level_by_user_id = result.scalars().first()
        return result_daily_risk_level_by_user_id

    async def find_risk_level_by_level(level_risk):
        query = select(Insights_diabetic_risk).where(
            Insights_diabetic_risk.level == level_risk,
        )

        result = await session.execute(query)
        result_risk_level = result.scalars().first()

        return result_risk_level

    async def query_find_risk_by_date(userID, start_date, end_date):
        start_dates = datetime.strptime(start_date, "%Y-%m-%d")
        if not end_date:
            end_date = start_date
        end_dates = datetime.strptime(end_date, "%Y-%m-%d")
        end_dates = end_dates + timedelta(days=1)
        query = (
            select(Daily_diabetic_risk_level)
            .order_by(Daily_diabetic_risk_level.date.desc())
            .where(
                Daily_diabetic_risk_level.user_id == userID,
                Daily_diabetic_risk_level.date >= start_dates,
                Daily_diabetic_risk_level.date < end_dates,
            )
        )
        result = await session.execute(query)
        result_risk_by_date = result.scalars().all()

        return result_risk_by_date

    async def query_find_risk_by_latest(userID, end_date):
        try:
            query = (
                select(Daily_diabetic_risk_level)
                .order_by(Daily_diabetic_risk_level.date.desc())
                .where(
                    Daily_diabetic_risk_level.user_id == userID,
                    Daily_diabetic_risk_level.date <= end_date,
                )
            )
            result = await session.execute(query)
            result_risk_by_date = result.scalars().first()

            return result_risk_by_date
        except Exception as err:
            await session.rollback()
            log.info({"error query_find_risk_by_latest, rollback success", err})
            raise
        finally:
            await session.close()

    async def query_find_application_id_by_access_token(access_token):
        query = select(AccesToken).where(AccesToken.access_token == access_token)
        result = await session.execute(query)
        accessToken = result.scalars().first()

        query = select(KeySecret).where(KeySecret.client_key == accessToken.client_key)
        result = await session.execute(query)
        keySecret = result.scalars().first()
        return keySecret.application_id

    async def get_consumer_by_application_id(
        KAFKA_CONSUMER_GROUP_PREFIX, application_id
    ):
        query = select(MeasurementCallbackConsumer).where(
            MeasurementCallbackConsumer.consumer_group_id
            == f"client_{KAFKA_CONSUMER_GROUP_PREFIX}-{application_id}"
        )
        result = await session.execute(query)
        callbackConsumer = result.scalars().first()

        return callbackConsumer

    async def get_callback_task_by_application_id(application_id):
        # checkAppID = db.text(
        #     " SELECT * FROM client.application WHERE application_id = "
        #     + str(applicationID)
        # )
        # executeQuery = db.engine.execute(checkAppID)
        queryText = """SELECT measurement_id, payload, attempts FROM jobs.measurement_callback_task WHERE ref_consumer_id = :application_id;"""
        # textualSQL = queryText.columns(MeasurementCallbackTask.measurement_id, MeasurementCallbackTask.payload, MeasurementCallbackTask.attempts)
        # orm_sql = select(User).from_statement(textualSQL)

        # query = select(MeasurementCallbackTask).where(
        #     MeasurementCallbackTask.ref_consumer_id == application_id
        # )
        # query.execution_options
        result = await session.execute(queryText, {"application_id": application_id})
        callbackTask = result.fetchall()
        # callbackTask = result.scalars().all()

        return callbackTask

    async def get_all_client_consumers():
        query = select(MeasurementCallbackConsumer)
        result = await session.execute(query)
        consumers = result.scalars().all()

        return consumers

    async def insert_measurement(user_id, req_data):
        try:
            await session.flush()
            start = DateTimeHelper.build_datetime_obj(req_data["start"])
            end = DateTimeHelper.build_datetime_obj(req_data["end"])
            model_no = req_data["wearableModelNo"]
            fasting = req_data["fasting"]
            within2HrsMeal = req_data["within2HrsMeal"]
            input_data = Measurement(
                user_id=user_id,
                start_time=start,
                end_time=end,
                model_no=model_no,
                bg_classification=None,
                probability=None,
                fasting=fasting,
                within_2hrs_meal=within2HrsMeal,
                completed_progress=False,
            )
            session.add(input_data)
            await session.commit()
            await session.refresh(input_data)
            return input_data.measurement_id

        except Exception as err:
            await session.rollback()
            log.info({"error insert measurement, rollback success", err})
            raise
        finally:
            await session.close()

    async def update_measurement(uuid_measurement, result_script):
        try:
            status_bgm = result_script["bgmPrediction"]["class"]
            prob = result_script["bgmPrediction"]["prob"]
            uptd = (
                update(Measurement)
                .where(Measurement.measurement_id == uuid_measurement)
                .values(
                    bg_classification=status_bgm,
                    probability=prob,
                    completed_progress=True,
                )
                .returning(Measurement)
            )
            measurement = ""
            for row in await session.execute(uptd):
                measurement = row

            await session.commit()
            return measurement

        except Exception as err:
            await session.rollback()
            log.info({"error update measurement, ", err})
            raise err
        # finally:
        #     session.close()

    async def insert_daily_predict(user_id, risk_code, start_date, measurement_uuid):
        try:
            # await session.flush()

            input_data = Daily_diabetic_risk_level(
                date=start_date.date(),
                user_id=user_id,
                risk_code=risk_code,
                measurement_id=measurement_uuid,
            )
            session.add(input_data)
            await session.commit()
            await session.refresh(input_data)
            return input_data.risk_code
        except Exception as err:
            await session.rollback()
            log.info({"error insert daily risk level, rollback success", err})
            raise
        finally:
            await session.close()

    async def update_daily_predict(user_id, risk_code_update, start_date):
        try:
            uptd = (
                update(Daily_diabetic_risk_level)
                .where(
                    Daily_diabetic_risk_level.date == start_date.date(),
                    Daily_diabetic_risk_level.user_id == user_id,
                )
                .values(risk_code=risk_code_update)
            )

            await session.execute(uptd)
            await session.commit()
            return risk_code_update
        except Exception as err:
            await session.rollback()
            log.info({"error update daily risk level, rollback success", err})
            raise err
        # finally:
        #     session.close()

    async def insert_ppg(user_id, req_data, store_data_measurement):
        try:
            # await session.flush()
            insert_ppg_data = []
            timestamp_data = []
            ppgData = req_data["ppgData"]
            start = DateTimeHelper.build_datetime_obj(req_data["start"])
            model_no = req_data["wearableModelNo"]
            for index, value in enumerate(eval(ppgData)):
                if value["timestamp"] not in timestamp_data:
                    timestamp_data.append(value["timestamp"])
                    dataPpg = value["ppg"]
                    date_time_obj = DateTimeHelper.string_to_time(value["timestamp"])
                    data_time = date_time_obj.isoformat(timespec="milliseconds")
                    date_time = DateTimeHelper.merge_date_time(start, data_time)

                    for i, data in enumerate(dataPpg):
                        time_final = DateTimeHelper.add_millisecond_time(date_time)
                        data_to_save = Ppg(
                            time=time_final,
                            user_id=user_id,
                            measurement_id=store_data_measurement,
                            datasource=model_no,
                            ppg=data,
                        )
                        insert_ppg_data.append(data_to_save)
                        date_time = DateTimeHelper.add_millisecond_time(date_time)
            session.add_all(insert_ppg_data)
            # await session.commit()
            return store_data_measurement
        except Exception as err:
            # await session.rollback()
            log.info({"error insert_ppg, rollback success", err})
            raise
        # finally:
        #     session.close()

    async def update_daily_measurement_id(user_id, id_measurement, start_date):
        try:
            # await session.flush()

            uptd = (
                update(Daily_diabetic_risk_level)
                .where(
                    Daily_diabetic_risk_level.date == start_date.date(),
                    Daily_diabetic_risk_level.user_id == user_id,
                )
                .values(measurement_id=id_measurement)
            )
            await session.execute(uptd)
            await session.commit()
            return id_measurement
        except Exception as err:
            await session.rollback()
            log.info({"error update daily risk level, ", err})
            raise err
        # finally:
        #     session.close()

    async def remove_measurement_callback_task(measurement_id):
        try:
            queryText = text(
                """DELETE FROM jobs.measurement_callback_task WHERE measurement_id = :measurement_id;"""
            )

            await session.execute(queryText, {"measurement_id": str(measurement_id)})
            await session.commit()
        except Exception as err:
            await session.rollback()
            log.info({"error remove callback task, ", err})
            raise err
        finally:
            await session.close()

    async def add_measurement_callback_task(
        measurement_id, application_id, payload, attempts, reserved_at, available_at
    ):
        try:
            input_data = MeasurementCallbackTask(
                measurement_id=measurement_id,
                ref_consumer_id=application_id,
                payload=payload,
                attempts=attempts,
                reserved_at=reserved_at,
                available_at=available_at,
            )
            session.add(input_data)
            await session.commit()
        except Exception as err:
            await session.rollback()
            log.info({"error insert measurement callback task => ", err})
            raise err
        finally:
            await session.close()

    async def add_measurement_consumer(consumer_group_id, callback_request):
        measurementCallbackConsumerAlreadyExist = True
        try:
            # check if existing consumer already exist
            query = select(MeasurementCallbackConsumer).where(
                MeasurementCallbackConsumer.consumer_group_id == consumer_group_id
            )
            result = await session.execute(query)
            callbackConsumer = result.scalars().first()

            if not callbackConsumer:
                # if not exist, then create new
                measurementCallbackConsumerAlreadyExist = False
                input_data = MeasurementCallbackConsumer(
                    consumer_group_id=consumer_group_id,
                    callback_url=callback_request["callback_url"],
                    callback_headers=callback_request["callback_headers"],
                )
                session.add(input_data)
                await session.commit()

            return measurementCallbackConsumerAlreadyExist
        except Exception as err:
            await session.rollback()
            log.info({"error insert measurement consumer => ", err})
            raise
        finally:
            await session.close()

    async def remove_measurement_consumer(consumer_group_id):
        try:
            queryDelete = delete(MeasurementCallbackConsumer).where(
                MeasurementCallbackConsumer.consumer_group_id == consumer_group_id
            )

            result = await session.execute(queryDelete)
            # log.info({"delete result => ", result.rowcount})

            await session.commit()
            return result.rowcount
        except Exception as err:
            await session.rollback()
            log.info({"error insert measurement consumer => ", err})
            raise
        finally:
            await session.close()

    async def update_callback_task_attempt(measurement_id, lastAttemptCount):
        try:
            uptd = (
                update(MeasurementCallbackTask)
                .where(MeasurementCallbackTask.measurement_id == measurement_id)
                .values(attempts=lastAttemptCount + 1)
            )
            await session.execute(uptd)
            await session.commit()
        except Exception as err:
            await session.rollback()
            log.info({"error update daily risk level, ", err})
            raise err
        finally:
            await session.close()

    async def delete_ppg(user_id):
        try:
            delete_ppg = (
                "DELETE FROM raw_health_data.ppg WHERE raw_health_data.ppg.user_id = "
                + user_id
                + ";"
            )
            await session.execute(delete_ppg)
            await session.commit()
            return "success"
        except Exception as err:
            await session.rollback()
            log.info({"error delete ppg, rollback success", err})
            raise err

    async def delete_risk_level(user_id):
        try:
            delete_risk = (
                "DELETE FROM bgm.daily_diabetic_risk_level WHERE bgm.daily_diabetic_risk_level.user_id = "
                + user_id
                + ";"
            )

            await session.execute(delete_risk)
            await session.commit()
            return "success"
        except Exception as err:
            await session.rollback()
            log.info({"error delete risk level, rollback success", err})
            raise err

    async def delete_measurement_by_user_id(user_id):
        try:
            delete_measurement = (
                "DELETE FROM bgm.measurement WHERE bgm.measurement.user_id = "
                + user_id
                + ";"
            )

            await session.execute(delete_measurement)
            await session.commit()
            return "success"
        except Exception as err:
            await session.rollback()
            log.info({"error delete measurement, rollback success", err})
            raise err

    async def delete_measurement(measurement_id):
        delet = delete(Measurement).where(Measurement.measurement_id == measurement_id)
        delete_res = await session.execute(delet)
        if delete_res.rowcount == 0:
            raise ValueError("test case delete_measurement failed")
        await session.commit()

    async def delete_diabetic_risk(user_id, date):
        delet = delete(Daily_diabetic_risk_level).where(
            Daily_diabetic_risk_level.user_id == user_id,
            Daily_diabetic_risk_level.date == date,
        )
        delete_res = await session.execute(delet)
        if delete_res.rowcount == 0:
            raise ValueError("test case delete_diabetic_risk failed")
        await session.commit()

    async def query_find_dc_mode():
        query = select(Dc_mode)

        result = await session.execute(query)
        result_dc_mode = result.scalars().first()

        return result_dc_mode
