from datetime import datetime

from sqlalchemy import ForeignKey, String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.business import Business
    from app.models.job import Job
    
class Customers(Base):
    __tablename__ = "customers"

    id:Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id:Mapped[int] = mapped_column(ForeignKey("businesses.id"), index=True, nullable=False)
    name:Mapped[str] = mapped_column(String(50),nullable=False)
    phone:Mapped[str | None] = mapped_column(String(50))
    address:Mapped[str | None] = mapped_column(String(200))

    business: Mapped["Business"] = relationship("Business", back_populates="customers")
    jobs: Mapped[list["Job"]] = relationship(
        "Job", back_populates="customer", cascade="all, delete-orphan"
    )