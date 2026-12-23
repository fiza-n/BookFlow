from datetime import datetime, UTC

from sqlalchemy import DateTime, ForeignKey, String, func, Integer
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base

class Users(Base):
    __tablename__ = "users"

    id:Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id:Mapped[int] = mapped_column(ForeignKey="business_id", index=True,nullable=False)
    email:Mapped[str] = mapped_column(String(255), unique=True,nullable=False)
    password_hash:Mapped[str] = mapped_column(String(255))
    role:Mapped[str] = mapped_column(String(50))
    created_at:Mapped[datetime] = mapped_column(DateTime(timezone=True), default = lambda:datetime.now(UTC))