from pydantic import ConfigDict, BaseModel, Field
from datetime import datetime

class BusinessBase(BaseModel):
    name: str =  Field(min_length=1, max_length=50)

class BusinessCreate(BusinessBase):
    pass

class BusinessResponse(BusinessBase):
    id: int
    create_at: datetime
    model_config = ConfigDict(from_attributes=True)
