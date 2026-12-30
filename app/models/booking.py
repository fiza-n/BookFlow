from datetime import datetime, UTC

from sqlalchemy import DateTime, ForeignKey, String, func, Integer,UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
from app.db.base import Base

if TYPE_CHECKING:
    from app.models.job import Job
    from app.models.technician import Technicians
    from app.models.business import Business

class Bookings(Base):
    __tablename__ = "bookings"

    id:Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id:Mapped[int] = mapped_column(ForeignKey("businesses.id"), index=True, nullable=False)
    technician_id:Mapped[int] = mapped_column(ForeignKey("technicians.id"), index=True, nullable=False)
    job_id:Mapped[int] = mapped_column(ForeignKey("jobs.id"), index=True, nullable=False)
    status:Mapped[str] = mapped_column(String(50))
    start_time:Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_time:Mapped[datetime] =  mapped_column(DateTime(timezone=True), nullable=False)
    idempotency_key:Mapped[str | None] = mapped_column(String(255))

    __table_args__ = (
        UniqueConstraint("business_id", "idempotency_key",
                         name="uq_bookings_business_idempotency"),
    )
    business: Mapped["Business"] = relationship("Business", back_populates="bookings")
    technician: Mapped["Technicians"] = relationship("Technicians", back_populates="bookings")
    job: Mapped["Job"] = relationship("Job", back_populates="bookings")