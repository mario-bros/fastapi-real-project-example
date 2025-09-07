from typing import List, Set
import asyncio, logging, json
from random import randint
from kafka import TopicPartition
from aiokafka import AIOKafkaConsumer
from aiokafka.helpers import create_ssl_context

from fastapi import FastAPI, Request, Depends, status
from fastapi.encoders import jsonable_encoder
from fastapi.middleware import Middleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from api import router
from api.home.home import home_router
from core.config import config
from core.exceptions import CustomException
from core.fastapi.dependencies import Logging
from core.fastapi.middlewares import (
    AuthorizationMiddleware,
    OAuthBackend,
    SQLAlchemyMiddleware,
    ResponseLogMiddleware,
)
from core.helpers.cache import Cache, RedisBackend, CustomKeyMaker
from core.helpers.kafka_consumer import bgm_predict_consumer
from app.bgm.services.client import ClientPrediction


save_path = config.SAVE_PATH


def init_routers(app_: FastAPI) -> None:
    app_.include_router(home_router)
    app_.include_router(router)


def init_listeners(app_: FastAPI) -> None:
    # Exception handler
    @app_.exception_handler(CustomException)
    async def custom_exception_handler(request: Request, exc: CustomException):
        return JSONResponse(
            status_code=exc.code,
            content={
                "status": False,
                "error_code": exc.error_code,
                "message": exc.message,
            },
        )

    @app_.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            # content=jsonable_encoder({"status": False, "message": exc.errors(), "body": exc.body}),
            content=jsonable_encoder({"status": False, "message": exc.errors()}),
        )


def on_auth_error(request: Request, exc: Exception):
    status_code, error_code, message = 401, None, str(exc)
    if isinstance(exc, CustomException):
        status_code = int(exc.code)
        error_code = exc.error_code
        message = exc.message

    return JSONResponse(
        status_code=status_code,
        content={"error_code": error_code, "message": message},
    )


def make_middleware() -> List[Middleware]:
    middleware = [
        Middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        ),
        Middleware(SQLAlchemyMiddleware),
        Middleware(
            AuthorizationMiddleware,
            backend=OAuthBackend(),
            on_error=on_auth_error,
        ),
        Middleware(ResponseLogMiddleware),
    ]
    return middleware


def init_cache() -> None:
    Cache.init(backend=RedisBackend(), key_maker=CustomKeyMaker())


def create_app() -> FastAPI:
    app_ = FastAPI(
        title="Hide",
        description="Hide API",
        version="1.0.0",
        docs_url=None if config.ENVIRONMENT == "production" else "/bgem/docs",
        redoc_url=None if config.ENVIRONMENT == "production" else "/bgem/redoc",
        dependencies=[Depends(Logging)],
        middleware=make_middleware(),
    )
    init_routers(app_=app_)
    init_listeners(app_=app_)
    init_cache()
    return app_


app = create_app()

# global variables
consumer_task = None
consumer = None

KAFKA_TOPIC_PREDICTION = config.KAFKA_TOPIC_PREDICTION
KAFKA_CONSUMER_GROUP_PREFIX = config.KAFKA_CONSUMER_GROUP_PREFIX
KAFKA_BOOTSTRAP_SERVERS = config.KAFKA_BOOTSTRAP_SERVERS
KAFKA_SASL_MECHANISM = config.KAFKA_SASL_MECHANISM
KAFKA_SECURITY_PROTOCOL = config.KAFKA_SECURITY_PROTOCOL
KAFKA_SASL_USERNAME = config.KAFKA_SASL_USERNAME
KAFKA_SASL_PASSWORD = config.KAFKA_SASL_PASSWORD

# initialize logger
log = logging.getLogger()
gunicorn_logger = logging.getLogger("gunicorn.error")
log.handlers = gunicorn_logger.handlers
log.setLevel(gunicorn_logger.level)


@app.on_event("startup")
async def startup_event():
    log.info("Initializing API ...")
    await initialize()
    await consume()

    await initialize_client_consumer_groups()


@app.on_event("shutdown")
async def shutdown_event():
    # global consumer
    log.info("Shutting down API")
    consumer_task.cancel()
    await consumer.stop()

    for clientConsumerTask in clientConsumerGroupsTasks:
        clientConsumerTask.cancel()
    for clientConsumer in clientConsumerGroups:
        await clientConsumer.stop()


async def initialize():
    logger = logging.getLogger("aiokafka")
    logger.setLevel(logging.INFO)
    loop = asyncio.get_event_loop()
    global consumer
    group_id = f"{KAFKA_CONSUMER_GROUP_PREFIX}-{randint(0, 10000)}"
    log.debug(
        f"Initializing KafkaConsumer for topic {KAFKA_TOPIC_PREDICTION}, group_id {group_id}"
        f" and using bootstrap servers {KAFKA_BOOTSTRAP_SERVERS}"
    )
    consumer = AIOKafkaConsumer(
        KAFKA_TOPIC_PREDICTION,
        loop=loop,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        sasl_mechanism=KAFKA_SASL_MECHANISM,
        security_protocol=KAFKA_SECURITY_PROTOCOL,
        sasl_plain_username=KAFKA_SASL_USERNAME,
        sasl_plain_password=KAFKA_SASL_PASSWORD,
        group_id=group_id,
        ssl_context=create_ssl_context(),
    )
    # get cluster layout and join group
    await consumer.start()

    partitions: Set[TopicPartition] = consumer.assignment()
    nr_partitions = len(partitions)
    if nr_partitions != 1:
        log.warning(
            f"Found {nr_partitions} partitions for topic {KAFKA_TOPIC_PREDICTION}. Expecting "
            f"only one, remaining partitions will be ignored!"
        )
    for tp in partitions:
        # get the log_end_offset
        end_offset_dict = await consumer.end_offsets([tp])
        end_offset = end_offset_dict[tp]

        if end_offset == 0:
            log.warning(
                f"Topic ({KAFKA_TOPIC_PREDICTION}) has no messages (log_end_offset: "
                f"{end_offset}), skipping initialization ..."
            )
            return

        log.debug(f"Found log_end_offset: {end_offset} seeking to {end_offset-1}")
        consumer.seek(tp, end_offset - 1)
        msg = await consumer.getone()

        return


async def consume():
    global consumer_task
    consumer_task = asyncio.create_task(send_consumer_message(consumer))


async def send_consumer_message(consumer):
    try:
        async for msg in consumer:
            await bgm_predict_consumer(msg)
    finally:
        await consumer.stop()


async def initialize_client_consumer_groups():
    global clientConsumerGroups, clientConsumerGroupsTasks
    (
        clientConsumerGroups,
        clientConsumerGroupsTasks,
    ) = await ClientPrediction.recreate_all_client_consumers()
