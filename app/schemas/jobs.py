from pydantic import ConfigDict, Field, BaseModel


class JobBase(BaseModel):
    title: str = Field(min_length=5, max_length=50)
    description: str = Field(min_length=1, max_length=500)


class JobCreate(JobBase):
    business_id: int
    pass

class JobResponse(JobBase):
    id: int
    business_id: int
    customer_id: int
    model_config= ConfigDict(from_attributes=True)

