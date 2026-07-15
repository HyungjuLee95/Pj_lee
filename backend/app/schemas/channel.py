from typing import Literal

from pydantic import BaseModel, Field


class ChannelTarget(BaseModel):
    component_id: str
    channel_id: str


class ChannelControlRequest(BaseModel):
    sid: str
    action: Literal["START", "STOP"]
    channels: list[ChannelTarget] = Field(min_length=1)
