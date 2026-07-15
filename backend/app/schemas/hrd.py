from pydantic import BaseModel


class TestMessageRequest(BaseModel):
    if_id: str
    server: str
    sid: str
