from pydantic import BaseModel, Field


class ChangePasswordRequest(BaseModel):
    new_password: str = Field(pattern=r"^\d{4}$")
