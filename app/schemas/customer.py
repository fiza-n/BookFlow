from pydantic import ConfigDict, Field, BaseModel



class  CustomerBase(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    phone: str = Field(min_length=7, max_length=50)
    address: str = Field(min_length=10, max_length=200)


class CustomerCreate (CustomerBase):
    pass

class CustomerResponse (CustomerBase):
    id: int
    business_id: int
    model_config= ConfigDict(from_attributes=True)

