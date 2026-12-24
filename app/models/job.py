

from sqlalchemy import  ForeignKey,String,Integer
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base

class Job(Base):
    __tablename__ = "jobs"

    id:Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id:Mapped[int] = mapped_column(ForeignKey="business_id", index=True,nullable=False)
    customer_id:Mapped[int] = mapped_column(ForeignKey="customer_id", index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(50), nullable=False)
    description:Mapped[str] = mapped_column(String(500))
    