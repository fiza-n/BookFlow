from datetime import datetime, UTC

from sqlalchemy import DateTime,ForeignKey, String, Integer
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base

class Technicians(Base):
    __tablename__ = "technicians"

    id:Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id:Mapped[int] = mapped_column(ForeignKey="business_id", index=True, nullable=False)
    user_id:Mapped[int] = mapped_column(ForeignKey="user_id", index=True, nullable=False)
    name:Mapped[str] = mapped_column(String(50),nullable=False)
    phone:Mapped[int] = mapped_column(String(50))
    status:Mapped[str] = mapped_column(String(50))
    created_at:Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda:datetime.now(UTC))