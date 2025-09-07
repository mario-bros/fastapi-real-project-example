import asyncio, logging, aiohttp, json
from fastapi.responses import JSONResponse
from aiokafka import AIOKafkaConsumer
from aiokafka.helpers import create_ssl_context

from api.bgm.response.measurement import (
    SubscribeMeasurementResponse,
    UnsubscribeMeasurementResponse,
)
from app.bgm.query.bgm import BgmQuery
from core.db import session
from core.config import config
from core.exceptions.base import CustomException


KAFKA_CONFIG = {
    "KAFKA_TOPIC_PREDICTION": config.KAFKA_TOPIC_PREDICTION,
    "KAFKA_BOOTSTRAP_SERVERS": config.KAFKA_BOOTSTRAP_SERVERS,
    "KAFKA_SASL_MECHANISM": config.KAFKA_SASL_MECHANISM,
    "KAFKA_SECURITY_PROTOCOL": config.KAFKA_SECURITY_PROTOCOL,
    "KAFKA_SASL_USERNAME": config.KAFKA_SASL_USERNAME,
    "KAFKA_SASL_PASSWORD": config.KAFKA_SASL_PASSWORD,
    "KAFKA_CONSUMER_GROUP_PREFIX": config.KAFKA_CONSUMER_GROUP_PREFIX,
}

# initialize logger
log = logging.getLogger()
gunicorn_logger = logging.getLogger("gunicorn.error")
log.handlers = gunicorn_logger.handlers
log.setLevel(gunicorn_logger.level)


class ClientPrediction:
    async def unsubscribe_measurement(access_token) -> UnsubscribeMeasurementResponse:
        try:
            application_id = await BgmQuery.query_find_application_id_by_access_token(
                access_token
            )
            group_id = (
                f"client_{KAFKA_CONFIG['KAFKA_CONSUMER_GROUP_PREFIX']}-{application_id}"
            )

            deletedRowCount = await BgmQuery.remove_measurement_consumer(group_id)

            if deletedRowCount > 0:
                response = UnsubscribeMeasurementResponse(
                    message="Callback Unsubscribe Success", success=True
                )
            else:
                response = JSONResponse(
                    status_code=404,
                    content={
                        "message": "You Have No Callback Registered",
                        "status": False,
                    },
                )

            return response
        except Exception as err:
            log.info({"err unsubscribe_measurement service": err})
            response = UnsubscribeMeasurementResponse(
                message="Callback Unsubscribe Failed", success=False
            )
            return response

    async def subscribe_measurement(
        request, access_token
    ) -> SubscribeMeasurementResponse:
        try:
            application_id = await BgmQuery.query_find_application_id_by_access_token(
                access_token
            )
            group_id = (
                f"client_{KAFKA_CONFIG['KAFKA_CONSUMER_GROUP_PREFIX']}-{application_id}"
            )

            consumerAlreadyExist = await BgmQuery.add_measurement_consumer(
                group_id, request
            )

            if not consumerAlreadyExist:
                await ClientPrediction.instantiate_consumer(group_id, application_id)
                response = SubscribeMeasurementResponse(
                    message="Callback Registered Success", success=True
                )
            else:
                response = SubscribeMeasurementResponse(
                    message="Callback Already Registered", success=False
                )

            return response
        except Exception as err:
            log.info({"err subscribe_measurement service": err})
            response = JSONResponse(
                status_code=500,
                content={
                    "message": "Callback Registered Failed",
                    "status": False,
                },
            )

            return response

    async def instantiate_consumer(group_id, application_id):
        loop = asyncio.get_event_loop()
        consumer = AIOKafkaConsumer(
            KAFKA_CONFIG["KAFKA_TOPIC_PREDICTION"],
            loop=loop,
            bootstrap_servers=KAFKA_CONFIG["KAFKA_BOOTSTRAP_SERVERS"],
            sasl_mechanism=KAFKA_CONFIG["KAFKA_SASL_MECHANISM"],
            security_protocol=KAFKA_CONFIG["KAFKA_SECURITY_PROTOCOL"],
            sasl_plain_username=KAFKA_CONFIG["KAFKA_SASL_USERNAME"],
            sasl_plain_password=KAFKA_CONFIG["KAFKA_SASL_PASSWORD"],
            group_id=group_id,
            ssl_context=create_ssl_context(),
        )

        # get cluster layout and join group
        await consumer.start()

        consumerTask = asyncio.create_task(
            ClientPrediction.send_consumer_long_running_task(
                consumer, str(application_id)
            )
        )

        await asyncio.sleep(0)

        return consumer, consumerTask

    async def send_consumer_long_running_task(consumer, application_id):
        try:
            async for msg in consumer:
                await ClientPrediction.long_consumer_task(application_id)

        except Exception as err:
            log.info({"err consumer=> ": err.message})

    async def long_consumer_task(application_id):
        log.info({"application_id => ": application_id})

        try:
            loopUntilMeasuremetCompleted = True
            while loopUntilMeasuremetCompleted:
                callbackConsumer = await BgmQuery.get_consumer_by_application_id(
                    KAFKA_CONFIG["KAFKA_CONSUMER_GROUP_PREFIX"], application_id
                )

                if callbackConsumer:
                    callbackTasks = await BgmQuery.get_callback_task_by_application_id(
                        application_id
                    )

                    print("callbackTasks count: " + str(len(callbackTasks)))
                    # if len(callbackTasks) >= 0:
                    if callbackTasks:
                        loopUntilMeasuremetCompleted = False

                        jsonExtract = lambda header_key, header_value: {
                            header_key: header_value
                        }
                        # logging.info("callbackTasks type =>", type(callbackTasks))

                        # for index, item in enumerate(callbackTasks):
                        for item in callbackTasks:
                            # log.info({"item found => ": item})
                            # log.info({"item found => ": item[1]})
                            measurementID = item[0]
                            payload = item[1]
                            attempts = item[2]

                            headers = {}
                            callbackURL = callbackConsumer.callback_url
                            callbackHeaders = callbackConsumer.callback_headers
                            for header in callbackHeaders:
                                keyValuePair = jsonExtract(**header)
                                headers.update(keyValuePair)
                            # print(headers)

                            try:
                                async with aiohttp.ClientSession() as endpointCallSession:
                                    async with endpointCallSession.post(
                                        callbackURL,
                                        headers=headers,
                                        json=json.loads(payload),
                                    ) as response:
                                        html = await response.text()
                                        responseStatus = response.status
                                        print("Body:", html)

                                        if responseStatus == 200:
                                            # success return from user-service
                                            log.info("-- response success")
                                            log.info(responseStatus)

                                            await BgmQuery.remove_measurement_callback_task(
                                                measurementID
                                            )
                                            # await session.delete(item)
                                            # await session.commit()
                                            # log.info({"item after delete => ": item})

                                        else:
                                            # failed return from user-service
                                            await BgmQuery.remove_measurement_callback_task(
                                                measurementID
                                            )
                                            log.info("-- response failed")
                                            log.info(responseStatus)

                            except aiohttp.ClientConnectorError as clientErr:
                                if attempts > 2:
                                    await BgmQuery.remove_measurement_callback_task(
                                        measurementID
                                    )
                                else:
                                    await BgmQuery.update_callback_task_attempt(
                                        measurementID, attempts
                                    )

                                log.info({"-- ClientConnectorError": clientErr})
                                raise CustomException(
                                    message="Callback service is down"
                                )

                            except aiohttp.ContentTypeError as clientErr:
                                if attempts > 2:
                                    await BgmQuery.remove_measurement_callback_task(
                                        measurementID
                                    )
                                else:
                                    await BgmQuery.update_callback_task_attempt(
                                        measurementID, attempts
                                    )

                                log.info({"-- ContentTypeError": clientErr})
                                raise CustomException(
                                    message="Internal error from callback service"
                                )

                            print("callback success")
                            await asyncio.sleep(2)

                    await asyncio.sleep(5)
                else:
                    pass
                    # loopUntilMeasuremetCompleted = False

        except Exception as err:
            log.info({"err in long_consumer_task": err})

    async def recreate_all_client_consumers():
        consumers = await BgmQuery.get_all_client_consumers()
        consumerTask = ""
        consumerTasks = []

        instantiatedConsumer = ""
        instantiatedConsumers = []

        for obj in consumers:
            print("client consumer_group_id:")
            groupID = obj.consumer_group_id
            applicationID = groupID.partition("-")
            applicationID = applicationID[2]
            # print (application_id)
            (
                instantiatedConsumer,
                consumerTask,
            ) = await ClientPrediction.instantiate_consumer(groupID, applicationID)
            instantiatedConsumers.append(instantiatedConsumer)
            consumerTasks.append(consumerTask)
            log.info({"instantiatedConsumers => ": instantiatedConsumers})
            log.info({"consumerTask => ": consumerTask})

        return instantiatedConsumers, consumerTasks
