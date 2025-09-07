from contextvars import ContextVar, Token
from typing import Union

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_scoped_session,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.sql.expression import Update, Delete, Insert
from core.config import config
from core.secret_manager.secrets_manager import get_secret
import json

session_context: ContextVar[str] = ContextVar("session_context")


def get_session_context() -> str:
    return session_context.get()


def set_session_context(session_id: str) -> Token:
    return session_context.set(session_id)


def reset_session_context(context: Token) -> None:
    session_context.reset(context)


SECRET_IDENTIFIER = config.SECRET_IDENTIFIER
db_auth = get_secret(SECRET_IDENTIFIER)
db_auth = json.loads(db_auth)
print(db_auth)
config_dict = {
    "user_name": db_auth["username"],
    "password": db_auth["password"],
    "host": db_auth["host"],
    "port": db_auth["port"],
    "db_name": db_auth["dbname"],
}
WRITER_DB_URL: str = f"postgresql+asyncpg://{config_dict['user_name']}:{config_dict['password']}@{config_dict['host']}:{config_dict['port']}/{config_dict['db_name']}"
READER_DB_URL: str = f"postgresql+asyncpg://{config_dict['user_name']}:{config_dict['password']}@{config_dict['host']}:{config_dict['port']}/{config_dict['db_name']}"

engines = {
    "writer": create_async_engine(WRITER_DB_URL, pool_recycle=3600),
    "reader": create_async_engine(READER_DB_URL, pool_recycle=3600),
}


class RoutingSession(Session):
    def get_bind(self, mapper=None, clause=None, **kw):
        if self._flushing or isinstance(clause, (Update, Delete, Insert)):
            return engines["writer"].sync_engine
        else:
            return engines["reader"].sync_engine


async_session_factory = sessionmaker(
    class_=AsyncSession, sync_session_class=RoutingSession, expire_on_commit=False
)
session: Union[AsyncSession, async_scoped_session] = async_scoped_session(
    session_factory=async_session_factory,
    scopefunc=get_session_context,
)
Base = declarative_base()
