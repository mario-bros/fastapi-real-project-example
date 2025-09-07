from typing import Union
from pydantic import BaseModel


class DeviceEntity(BaseModel):
    userID: Union[str, None] = None
    client_user_id: Union[str, None] = None
    device_id: Union[str, None] = None
    application_id: Union[str, None] = None
    status: str
    token: Union[str, None] = None
