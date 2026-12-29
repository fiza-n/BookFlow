
from sqlalchemy import ForeignKey, String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from app.models.customer import Customers
    from app.models.business import Business
    from app.models.booking import Bookings

class Job(Base):
    __tablename__ = "jobs"

    id:Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    business_id:Mapped[int] = mapped_column(ForeignKey("businesses.id"), index=True, nullable=False)
    customer_id:Mapped[int] = mapped_column(ForeignKey("customers.id"), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(50), nullable=False)
    description:Mapped[str | None] = mapped_column(String(500))

    business: Mapped["Business"] = relationship("Business", back_populates="jobs")
    customer: Mapped["Customers"] = relationship("Customers", back_populates="jobs")
    bookings: Mapped[list["Bookings"]] = relationship(
        "Bookings", back_populates="job", cascade="all, delete-orphan"
    )
    