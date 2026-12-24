from pydantic import ConfigDict, Field, BaseModel
from datetime import datetime
from typing import Literal

StatusModel = Literal["busy", "available", "offline"]

class TechnicianBase(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    phone: str = Field(min_length=7, max_length=50)
    status: StatusModel = "available"

class TechnicianCreate(TechnicianBase):
    user_id: int
    pass

class TechnicianResponse(TechnicianBase):
    id: int
    business_id: int
    user_id: int
    created_at: datetime
    model_config= ConfigDict(from_attributes=True)

