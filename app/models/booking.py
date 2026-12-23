from datetime import datetime, UTC

from sqlalchemy import DateTime, ForeignKey, String, func, Integer
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base

class Bookings(Base):
    __tablename__ = "bookings"

    id:Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id:Mapped[int] = mapped_column(ForeignKey="business_id", index=True,nullable=False)
    technician_id:Mapped[int] = mapped_column(ForeignKey="technician_id", index=True,nullable=False)
    job_id:Mapped[int] = mapped_column(ForeignKey="job_id", index=True,nullable=False)
    start_time:Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_time:Mapped[datetime] =  mapped_column(DateTime(timezone=True), nullable=False)