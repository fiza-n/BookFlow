from datetime import datetime

from sqlalchemy import  String,Integer
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base

class Customers(Base):
    __tablename__ = "customers"

    id:Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id:Mapped[int] = mapped_column(ForeignKey="business_id", index=True,nullable=False)
    name:Mapped[str] = mapped_column(String(50),nullable=False)
    phone:Mapped[int] = mapped_column(String(50))
    address:Mapped[str] = mapped_column(String(200))