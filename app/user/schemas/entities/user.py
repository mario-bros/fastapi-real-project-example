from typing import Union
from pydantic import BaseModel


class UserEntity(BaseModel):
    # age: Union[str, None] = None
    # gender: Union[str, None] = None
    age: int = None
    gender: str = None
    weight: float = 0
    height: int = 0

    family_history: bool = False
    high_cholesterol: bool = False


class TokenRequestEntity(BaseModel):
    userID: int = 0
    device_id: str = None
