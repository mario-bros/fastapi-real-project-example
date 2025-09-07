from sqlalchemy import Column, Unicode, BigInteger, Boolean, Integer, String, Float

from core.db import Base
from core.db.mixins import TimestampMixin


class User(Base, TimestampMixin):
    __tablename__ = "user"
    __table_args__ = {"schema": "core_user"}

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    age = Column(Integer, nullable=False)
    gender = Column(String(10), nullable=False)
    weight = Column(Float, nullable=False)
    height = Column(Integer, nullable=False)

    family_history = Column(Boolean, nullable=False, default=False)
    high_cholesterol = Column(Boolean, nullable=False, default=False)
