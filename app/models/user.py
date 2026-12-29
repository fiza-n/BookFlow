from datetime import datetime, UTC

from sqlalchemy import DateTime, ForeignKey, String, func, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from app.models.business import Business
    from app.models.technician import Technicians
   

class Users(Base):
    __tablename__ = "users"

    id:Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id:Mapped[int] = mapped_column(ForeignKey("businesses.id"), index=True, nullable=False)
    email:Mapped[str] = mapped_column(String(255), unique=True,nullable=False)
    password_hash:Mapped[str] = mapped_column(String(255))
    role:Mapped[str] = mapped_column(String(50))
    created_at:Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda:datetime.now(UTC))

    business: Mapped["Business"] = relationship("Business", back_populates="users")
    technician: Mapped["Technicians | None"] = relationship(
        "Technicians", back_populates="user", uselist=False
    )