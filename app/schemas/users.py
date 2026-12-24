from pydantic import ConfigDict, BaseModel, Field, EmailStr
from datetime import datetime
from typing import Literal

UserRole = Literal["dispatcher", "technician", "admin"]

class UserBase(BaseModel):
    email: EmailStr
    role: UserRole = "technician"

class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=50)
    business_id:int
    pass

class UserResponse(UserBase):
    id: int
    business_id:int
    created_at:datetime
    model_config = ConfigDict(from_attributes=True)

class UserLogin(BaseModel):
    password: str 
    email: EmailStr


class UserPublic(BaseModel):
    id:int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class UserPrivate(UserPublic):
    email:EmailStr

class Token(BaseModel):
    access_token: str
    token_type:str
   



   