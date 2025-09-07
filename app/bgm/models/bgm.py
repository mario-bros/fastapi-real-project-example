from sqlalchemy import (
    Column,
    Integer,
    BigInteger,
    Boolean,
    String,
    JSON,
    Float,
    TIMESTAMP,
    ForeignKey,
)
import uuid
from core.db import Base
from core.db.mixins import TimestampMixin
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql.functions import current_timestamp
from sqlalchemy.orm import relationship


class Measurement(Base, TimestampMixin):
    __tablename__ = "measurement"
    __table_args__ = {"schema": "bgm"}

    measurement_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(BigInteger, ForeignKey("core_user.user.id"), nullable=True)
    start_time = Column(TIMESTAMP, nullable=True)
    end_time = Column(TIMESTAMP, nullable=True)
    model_no = Column(String, nullable=True)
    bg_classification = Column(String, nullable=True)
    probability = Column(Float, nullable=True)
    fasting = Column(Boolean, nullable=True)
    within_2hrs_meal = Column(Boolean, nullable=True)
    completed_progress = Column(Boolean, nullable=True)
    actual_blood_glucose_lvl = Column(Float, nullable=True)


class Ppg(Base, TimestampMixin):
    __tablename__ = "ppg"
    __table_args__ = {"schema": "raw_health_data"}

    time = Column(TIMESTAMP(timezone=True), primary_key=True, nullable=True)
    user_id = Column(BigInteger, ForeignKey("core_user.user.id"), nullable=True)
    measurement_id = Column(
        UUID(as_uuid=True), ForeignKey("bgm.measurement.measurement_id"), nullable=True
    )
    datasource = Column(String, nullable=True)
    ppg = Column(BigInteger, nullable=True)


class Insights_diabetic_risk(Base, TimestampMixin):
    __tablename__ = "insights_diabetic_risk"
    __table_args__ = {"schema": "bgm"}

    risk_code = Column(String, primary_key=True, nullable=True)
    level = Column(String, nullable=True)
    description = Column(String, nullable=True)
    advice = Column(String, nullable=True)


class Daily_diabetic_risk_level(Base, TimestampMixin):
    __tablename__ = "daily_diabetic_risk_level"
    __table_args__ = {"schema": "bgm"}

    date = Column(TIMESTAMP, primary_key=True, nullable=True)
    user_id = Column(BigInteger, ForeignKey("core_user.user.id"), nullable=True)
    risk_code = Column(
        String, ForeignKey("bgm.insights_diabetic_risk.risk_code"), nullable=True
    )
    measurement_id = Column(
        UUID(as_uuid=True), ForeignKey("bgm.measurement.measurement_id"), nullable=True
    )


class MeasurementCallbackConsumer(Base):
    __tablename__ = "measurement_callback_consumer"
    __table_args__ = {"schema": "jobs"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    consumer_group_id = Column(String)
    callback_url = Column(String)
    callback_headers = Column(JSON)
    created_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=current_timestamp()
    )


class MeasurementCallbackTask(Base):
    __tablename__ = "measurement_callback_task"
    __table_args__ = {"schema": "jobs"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    measurement_id = Column(UUID(as_uuid=False), nullable=False)
    ref_consumer_id = Column(String, nullable=False)
    payload = Column(String, nullable=False)
    attempts = Column(Integer, nullable=False)
    reserved_at = Column(TIMESTAMP, nullable=True)
    available_at = Column(TIMESTAMP, nullable=True)
    created_at = Column(
        TIMESTAMP(timezone=True), nullable=False, server_default=current_timestamp()
    )


class KeySecret(Base, TimestampMixin):
    __tablename__ = "key_secret"
    __table_args__ = {"schema": "client_key_secret"}

    client_key = Column(String, primary_key=True, nullable=False)
    client_secret = Column(String, nullable=False)
    application_id = Column(UUID(as_uuid=True), default=uuid.uuid4, nullable=False)
    scope_id = Column(Integer, nullable=False)

    creation_date = Column(TIMESTAMP(timezone=False), nullable=False)
    expired_date = Column(TIMESTAMP(timezone=False), nullable=False)
    terminate_date = Column(TIMESTAMP(timezone=False), nullable=True)


class AccesToken(Base, TimestampMixin):
    __tablename__ = "access_token"
    __table_args__ = {"schema": "client_key_secret"}

    access_token = Column(String, primary_key=True)
    client_key = Column(String, ForeignKey(KeySecret.client_key), nullable=True)

    creation_date = Column(TIMESTAMP(timezone=False), nullable=False)
    expired_date = Column(TIMESTAMP(timezone=False), nullable=False)
    terminate_date = Column(TIMESTAMP(timezone=False), nullable=True)


class Dc_mode(Base, TimestampMixin):
    __tablename__ = "dc_mode"
    __table_args__ = {"schema": "bgm"}

    random_number = Column(BigInteger, primary_key=True, nullable=True)
