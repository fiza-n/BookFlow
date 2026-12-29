from datetime import datetime, UTC
from sqlalchemy import DateTime, Integer, String , func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
from app.db.base import Base

if TYPE_CHECKING:
    from app.models.user import Users
    from app.models.customer import Customers
    from app.models.job import Job
    from app.models.technician import Technicians
    from app.models.booking import Bookings
    
class Business(Base):
    __tablename__ = "businesses"

    id:Mapped[int]=mapped_column(Integer, primary_key=True)
    name:Mapped[str]=mapped_column(String(50))
    created_at:Mapped[datetime]=mapped_column(DateTime())

    users: Mapped[list["Users"]] = relationship(
        "Users", back_populates="business", cascade="all, delete-orphan"
    )
    customers: Mapped[list["Customers"]] = relationship(
        "Customers", back_populates="business", cascade="all, delete-orphan"
    )
    jobs: Mapped[list["Job"]] = relationship(
        "Job", back_populates="business", cascade="all, delete-orphan"
    )
    technicians: Mapped[list["Technicians"]] = relationship(
        "Technicians", back_populates="business", cascade="all, delete-orphan"
    )
    bookings: Mapped[list["Bookings"]] = relationship(
        "Bookings", back_populates="business", cascade="all, delete-orphan"
    )