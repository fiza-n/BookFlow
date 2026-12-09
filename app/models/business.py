from datetime import datetime, UTC
from sqlalchemy import DateTime, Integer, String , func
from sqlalchemy.orm import Mapped,mapped_column
from db.base import Base


class Business(Base):
    __tablename__ = "businesses"

    id:Mapped[int]=mapped_column(Integer, primary_key=True)
    name:Mapped[str]=mapped_column(String(200), nullable=False)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True, server_default=func.now()))