from pydantic import ConfigDict,AwareDatetime, BaseModel, Field
from datetime import datetime

class BookingBase(BaseModel):
    start_time: datetime
    end_time: datetime

class BookingCreate(BookingBase):
    business_id:int
    technician_id: int
    job_id:int
    pass

class BookingResponse(BookingBase):
    id: int
    business_id:int
    technician_id: int
    job_id:int
    model_config = ConfigDict(from_attributes=True)


