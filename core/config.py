from pydantic import BaseSettings


class Config(BaseSettings):
    ENVIRONMENT: str = "dev"
    DEBUG: bool = True
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 5006
    JWT_SECRET_KEY: str = "secret"
    JWT_ALGORITHM: str = "HS256"
    SENTRY_SDN: str = None
    CELERY_BROKER_URL: str = "amqp://user:bitnami@localhost:5672/"
    CELERY_BACKEND_URL: str = "redis://:password123@localhost:6379/0"
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    SAVE_PATH: str = "features/"
    SECRET_IDENTIFIER: str = "DEV/DbCreds/postgresql/actxa/ubuntu"

    KAFKA_TOPIC_PREDICTION: str = "prediction"
    KAFKA_TOPIC_PARTITION: int = 0
    KAFKA_CONSUMER_GROUP_PREFIX: str = "group"
    KAFKA_BOOTSTRAP_SERVERS: str = "rich-arachnid-12110-us1-kafka.upstash.io:9092"
    KAFKA_SASL_MECHANISM: str = "SCRAM-SHA-256"
    KAFKA_SECURITY_PROTOCOL: str = "SASL_SSL"
    KAFKA_SASL_USERNAME: str = (
        "cmljaC1hcmFjaG5pZC0xMjExMCSvEHgVVMQiXW-oz2D8quvCLnDds4f-e5tZSgo"
    )
    KAFKA_SASL_PASSWORD: str = (
        "9eD7RgAHzMt9KYy4Bf-ZxlWCBMo4lmD84BXRgQpt-fakh5AIIOtyF7dR-YVSdQkqILgYhQ=="
    )

    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    CLIENT_ADMIN_GET_PRIVILIEGES_EMAIL = "TESTER_MAIN@ins.com"
    CLIENT_ADMIN_GET_PRIVILIEGES_PASSWORD = (
        "jub#&BqWYST)Z!$Z+cIS9YMQtX$FCFb^$&j4KQc38Z9XcaDR7JgZ!H7VD)LIdrnM"
    )
    BASE_URL_USER_SERVICE = "https://insights-dev.actxa.com/user/api/v2/user/"
    BASE_URL_CLIENT_SERVICE = (
        "https://insights-dev.actxa.com/client-subscription/api/v1/"
    )
    PREDICTION_MODEL_1 = "main_v2_4_4_tracker.py"
    AWS_SECRET_AUTH = "DEV/Auth/insights-service"

    class Config:
        env_file = "./.env"


class DevelopmentConfig(Config):
    DEBUG: bool = True
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 5006
    JWT_SECRET_KEY: str = "secret"
    JWT_ALGORITHM: str = "HS256"
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    SAVE_PATH: str = "features/"
    SECRET_IDENTIFIER: str = "DEV/DbCreds/postgresql/actxa/ubuntu"

    KAFKA_TOPIC_PREDICTION: str = "prediction"
    KAFKA_TOPIC_PARTITION: int = 0
    KAFKA_CONSUMER_GROUP_PREFIX: str = "group"
    KAFKA_BOOTSTRAP_SERVERS: str = "rich-arachnid-12110-us1-kafka.upstash.io:9092"
    KAFKA_SASL_MECHANISM: str = "SCRAM-SHA-256"
    KAFKA_SECURITY_PROTOCOL: str = "SASL_SSL"
    KAFKA_SASL_USERNAME: str = (
        "cmljaC1hcmFjaG5pZC0xMjExMCSvEHgVVMQiXW-oz2D8quvCLnDds4f-e5tZSgo"
    )
    KAFKA_SASL_PASSWORD: str = (
        "9eD7RgAHzMt9KYy4Bf-ZxlWCBMo4lmD84BXRgQpt-fakh5AIIOtyF7dR-YVSdQkqILgYhQ=="
    )

    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_SECRET_AUTH = "DEV/Auth/insights-service"

    class Config:
        env_file = "./.env"


class LocalConfig(Config):
    DEBUG: bool = True
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 5006
    JWT_SECRET_KEY: str = "secret"
    JWT_ALGORITHM: str = "HS256"
    SAVE_PATH: str = "features/"
    SECRET_IDENTIFIER: str = "DEV/DbCreds/postgresql/actxa/ubuntu"

    KAFKA_TOPIC_PREDICTION: str = "prediction"
    KAFKA_TOPIC_PARTITION: int = 0
    KAFKA_CONSUMER_GROUP_PREFIX: str = "group"
    KAFKA_BOOTSTRAP_SERVERS: str = "rich-arachnid-12110-us1-kafka.upstash.io:9092"
    KAFKA_SASL_MECHANISM: str = "SCRAM-SHA-256"
    KAFKA_SECURITY_PROTOCOL: str = "SASL_SSL"
    KAFKA_SASL_USERNAME: str = (
        "cmljaC1hcmFjaG5pZC0xMjExMCSvEHgVVMQiXW-oz2D8quvCLnDds4f-e5tZSgo"
    )
    KAFKA_SASL_PASSWORD: str = (
        "9eD7RgAHzMt9KYy4Bf-ZxlWCBMo4lmD84BXRgQpt-fakh5AIIOtyF7dR-YVSdQkqILgYhQ=="
    )

    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_SECRET_AUTH = "DEV/Auth/insights-service"

    class Config:
        env_file = "./.env"


class ProductionConfig(Config):
    DEBUG: str = False
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 5006
    JWT_SECRET_KEY: str = "fastapi"
    JWT_ALGORITHM: str = "HS256"
    SAVE_PATH: str = "features/"
    SECRET_IDENTIFIER: str = "DEV/DbCreds/postgresql/actxa/ubuntu"

    KAFKA_TOPIC_PREDICTION: str = "prediction"
    KAFKA_TOPIC_PARTITION: int = 0
    KAFKA_CONSUMER_GROUP_PREFIX: str = "group"
    KAFKA_BOOTSTRAP_SERVERS: str = "rich-arachnid-12110-us1-kafka.upstash.io:9092"
    KAFKA_SASL_MECHANISM: str = "SCRAM-SHA-256"
    KAFKA_SECURITY_PROTOCOL: str = "SASL_SSL"
    KAFKA_SASL_USERNAME: str = (
        "cmljaC1hcmFjaG5pZC0xMjExMCSvEHgVVMQiXW-oz2D8quvCLnDds4f-e5tZSgo"
    )
    KAFKA_SASL_PASSWORD: str = (
        "9eD7RgAHzMt9KYy4Bf-ZxlWCBMo4lmD84BXRgQpt-fakh5AIIOtyF7dR-YVSdQkqILgYhQ=="
    )

    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_SECRET_AUTH = "PROD/Auth/insights-service"

    class Config:
        env_file = "./.env"


def get_config():
    base_config = Config()
    env = base_config.ENVIRONMENT
    config_type = {
        "dev": DevelopmentConfig(),
        "local": LocalConfig(),
        "prod": ProductionConfig(),
    }
    return config_type[env]


config: Config = get_config()
