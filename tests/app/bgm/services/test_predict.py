# import pytest, asyncio, logging, json, re
# from aiokafka import AIOKafkaConsumer
# from aiokafka.admin import AIOKafkaAdminClient
# from core.helpers.kafka_producer import kafka_producer
# from core.helpers.kafka_consumer import bgm_predict_consumer
# from uuid import uuid4
# from core.db.session import session, set_session_context, reset_session_context
# from core.config import config
# from app.client.services.client import ClientSubscriptionService
# from app.bgm.query.bgm import BgmQuery

# KAFKA_CONFIG = {
#     "KAFKA_TOPIC_PREDICTION": config.KAFKA_TOPIC_PREDICTION,
#     "KAFKA_BOOTSTRAP_SERVERS": "localhost:9092",
# }
# uuid_regex = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\Z"


# @pytest.mark.asyncio
# @pytest.mark.skip(reason="test can only be run in local which has open db connection")
# async def test_predict(
#     kafka_admin_client: AIOKafkaAdminClient, predict_bgm_request_before_deploy
# ):
#     logging.info("START test predict")
#     logging.info(
#         {"predict_bgm_request_before_deploy": predict_bgm_request_before_deploy}
#     )
#     context = set_session_context(session_id=str(uuid4()))

#     client_subscription_response = await ClientSubscriptionService.prediction_model(
#         predict_bgm_request_before_deploy["application_id"],
#         predict_bgm_request_before_deploy["device_id"],
#     )
#     logging.info({"client_subscription_response": client_subscription_response})
#     assert client_subscription_response["status"]["success"] == True
#     assert client_subscription_response["prediction_model"] == config.PREDICTION_MODEL_1

#     store_data_measurement = await BgmQuery.insert_measurement(
#         predict_bgm_request_before_deploy["userID"], predict_bgm_request_before_deploy
#     )
#     logging.info({"store_data_measurement": store_data_measurement})
#     assert re.match(uuid_regex, str(store_data_measurement))

#     value = {
#         "userID": predict_bgm_request_before_deploy["userID"],
#         "prediction_model": client_subscription_response["prediction_model"],
#         "wearableModelNo": predict_bgm_request_before_deploy["wearableModelNo"],
#         "fasting": predict_bgm_request_before_deploy["fasting"],
#         "within2HrsMeal": predict_bgm_request_before_deploy["within2HrsMeal"],
#         "start": predict_bgm_request_before_deploy["start"],
#         "end": predict_bgm_request_before_deploy["end"],
#         "ppgData": json.dumps(predict_bgm_request_before_deploy["ppgData"]),
#         "store_data_measurement": str(store_data_measurement),
#     }
#     producer_result = await kafka_producer(kafka_config=KAFKA_CONFIG, value=value)
#     logging.info({"producer_result": producer_result})
#     assert producer_result == True

#     loop = asyncio.get_event_loop()
#     consumer = AIOKafkaConsumer(
#         KAFKA_CONFIG["KAFKA_TOPIC_PREDICTION"],
#         loop=loop,
#         bootstrap_servers="localhost:9092",
#         group_id="group_id",
#         auto_offset_reset="earliest",
#         consumer_timeout_ms=5000,
#     )
#     await consumer.start()
#     msg = await consumer.getone()
#     logging.info({"kafka consumer message": msg})

#     consumer_result = await bgm_predict_consumer(msg)
#     logging.info({"consumer_result": consumer_result})
#     assert consumer_result["status"]["success"] == True
#     assert re.match(
#         r"True|False", consumer_result["data"]["result_script"]["status"]["status"]["success"]
#     )
#     assert re.match(r".", consumer_result["data"]["result_script"]["status"]["message"])
#     assert re.match(
#         r"None|Normal|Abnormal",
#         consumer_result["data"]["result_script"]["bgmPrediction"]["class"],
#     )
#     assert re.match(
#         r"^-?[0-9]\d*(\.\d+)?$",
#         str(consumer_result["data"]["result_script"]["bgmPrediction"]["prob"]),
#     )
#     assert (
#         consumer_result["data"]["update_measurement_result"]
#         == consumer_result["data"]["insert_ppg_result"]
#     )
#     await consumer.stop()
#     await session.remove()
#     reset_session_context(context=context)
#     logging.info("END test predict")
