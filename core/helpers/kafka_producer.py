from aiokafka import AIOKafkaProducer
from aiokafka.helpers import create_ssl_context
import logging, asyncio, json

# initialize logger
log = logging.getLogger()
gunicorn_logger = logging.getLogger("gunicorn.error")
log.handlers = gunicorn_logger.handlers
log.setLevel(gunicorn_logger.level)


async def kafka_producer(kafka_config: dict, value: dict) -> bool:
    try:
        value_json = json.dumps(value).encode("utf-8")
        loop = asyncio.get_event_loop()
        aioproducer = AIOKafkaProducer(
            loop=loop, bootstrap_servers=kafka_config["KAFKA_BOOTSTRAP_SERVERS"]
        )
        if (
            "KAFKA_SASL_MECHANISM" in kafka_config
            and "KAFKA_SECURITY_PROTOCOL" in kafka_config
            and "KAFKA_SASL_USERNAME" in kafka_config
            and "KAFKA_SASL_PASSWORD" in kafka_config
        ):
            aioproducer = AIOKafkaProducer(
                loop=loop,
                bootstrap_servers=kafka_config["KAFKA_BOOTSTRAP_SERVERS"],
                sasl_mechanism=kafka_config["KAFKA_SASL_MECHANISM"],
                security_protocol=kafka_config["KAFKA_SECURITY_PROTOCOL"],
                sasl_plain_username=kafka_config["KAFKA_SASL_USERNAME"],
                sasl_plain_password=kafka_config["KAFKA_SASL_PASSWORD"],
                ssl_context=create_ssl_context(),
            )
        await aioproducer.start()

        await aioproducer.send(
            kafka_config["KAFKA_TOPIC_PREDICTION"],
            value_json,
            partition=kafka_config["KAFKA_TOPIC_PARTITION"],
        )
        await aioproducer.stop()
        return True
    except Exception as err:
        log.info({"kafka producer error": err})
        return False
