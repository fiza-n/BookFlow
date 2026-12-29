from datetime import datetime, UTC

from sqlalchemy import DateTime, ForeignKey, String, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.user import Users
    from app.models.business import Business
    from app.models.booking import Bookings

class Technicians(Base):
    __tablename__ = "technicians"
    __table_args__ = (UniqueConstraint("user_id", name="uq_technicians_user_id"),)

    id:Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id:Mapped[int] = mapped_column(ForeignKey("businesses.id"), index=True, nullable=False)
    user_id:Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    name:Mapped[str] = mapped_column(String(50),nullable=False)
    phone:Mapped[str | None] = mapped_column(String(50))
    status:Mapped[str] = mapped_column(String(50))
    created_at:Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda:datetime.now(UTC))

    business: Mapped["Business"] = relationship("Business", back_populates="technicians")
    user: Mapped["Users | None"] = relationship("Users", back_populates="technician")
    bookings: Mapped[list["Bookings"]] = relationship(
        "Bookings", back_populates="technician", cascade="all, delete-orphan"
    )