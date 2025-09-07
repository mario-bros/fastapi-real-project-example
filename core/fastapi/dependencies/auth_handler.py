import logging
import jwt
from typing import Dict
from fastapi import HTTPException
from core.config import config


logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO
)

JWT_SECRET = config.JWT_SECRET_KEY
JWT_ALGORITHM = "HS256"


def decodeJWT(token: str) -> dict:
    try:
        decoded_token = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return decoded_token
    except Exception as err:
        raise Exception(err)
