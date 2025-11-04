#from pydantic import BaseModel, Field
from typing import List, Optional
from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
import sqlmodel
from timescaledb import TimescaleModel


def get_utc_now():
     return datetime.now(timezone.utc).replace(tzinfo=timezone.utc)

#page Visit at any give time

class EventModel(TimescaleModel, table=True):
   
    page: str = Field(index = True)
    user_agent : Optional[str] = Field(default="", index=True)
    ip_address  : Optional[str] = Field(default="", index=True)
    referrer : Optional[str] = Field(default="", index=True)
    session_id: Optional[str] = Field(default="", index=True)
    duration : Optional[int] = Field(default=0)

    __chunk_time_interval__ = "INTERVAL 1 day"
    __drop_after__ = "INTERVAL 3 months"

class EventCreateSchema(SQLModel):
    page : str
    user_agent : Optional[str] = Field(default="", index=True)
    ip_address  : Optional[str] = Field(default="", index=True)
    referrer : Optional[str] = Field(default="", index=True)
    session_id: Optional[str] = Field(default="", index=True)
    duration : Optional[int] = Field(default=0)
  

class EventUpdateSchema(SQLModel):
    description : str



class EventListSchema(SQLModel):
    results : List[EventModel]
    count: int

class EventBucketSchema(SQLModel):
    bucket: datetime
    page : str
    ua: Optional[str] = ""
    operation_system : Optional[str] = ""
    avg_duration : Optional[float] = 0.0
    count: int