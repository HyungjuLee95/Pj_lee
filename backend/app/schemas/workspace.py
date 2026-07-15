from datetime import datetime

from pydantic import BaseModel


class WorkspaceEventRequest(BaseModel):
    transfer_date: datetime | None = None
