from datetime import datetime

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import AwareDatetime, BaseModel, ConfigDict, model_validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.schemas.bookings import BookingCreate, BookingResponse, BookingStatus

from app.db.base import get_db
from app.models.booking import Bookings
from app.models.job import Job
from app.models.technician import Technicians

router = APIRouter(prefix="/bookings", tags=["bookings"])



# Postgres error codes: 23P01 = exclusion violation (Week 2 overlap constraint),
# 23505 = unique violation (Week 2 idempotency key)
CONFLICT_PGCODES = {"23P01", "23505"}


@model_validator(mode="after")
def check_times(self):
    if self.end_time <= self.start_time:
        raise ValueError("end_time must be after start_time")
    return self


class BookingUpdate(BaseModel):
    technician_id: int | None = None
    start_time: AwareDatetime | None = None
    end_time: AwareDatetime | None = None


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    business_id: int
    technician_id: int
    job_id: int
    start_time: datetime
    end_time: datetime
    status: str


# ---------- Helpers ----------
def get_booking_or_404(db: Session, booking_id: int) -> Bookings:
    booking = db.get(Bookings, booking_id)
    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking


def check_references(db: Session, business_id: int, technician_id: int, job_id: int) -> None:
    """The technician and the job must exist AND belong to the same business."""
    technician = db.get(Technicians, technician_id)
    if technician is None or technician.business_id != business_id:
        raise HTTPException(status_code=422, detail="Technician not found in this business")
    job = db.get(Job, job_id)
    if job is None or job.business_id != business_id:
        raise HTTPException(status_code=422, detail="Job not found in this business")
  
    


def find_booking_by_idempotency_key(
    db: Session, business_id: int, idempotency_key: str
) -> Bookings | None:
    stmt = select(Bookings).where(
        Bookings.business_id == business_id,
        Bookings.idempotency_key == idempotency_key,
    )
    return db.scalar(stmt)


def matches_booking_request(booking: Bookings, data: BookingCreate) -> bool:
    return (
        booking.technician_id == data.technician_id
        and booking.job_id == data.job_id
        and booking.start_time == data.start_time
        and booking.end_time == data.end_time
    )


def commit_or_409(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if getattr(exc.orig, "pgcode", None) in CONFLICT_PGCODES:
            raise HTTPException(status_code=409, detail="Booking conflicts with an existing booking")
        raise


def change_status(db: Session, booking_id: int, allowed_from: set[str], new_status: str) -> Bookings:
    booking = get_booking_or_404(db, booking_id)
    if booking.status not in allowed_from:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot change a {booking.status} booking to {new_status}",
        )
    booking.status = new_status
    commit_or_409(db)
    db.refresh(booking)
    return booking


# ---------- Endpoints ----------
@router.post("", response_model=BookingResponse, status_code=201)
def create_booking(
    data: BookingCreate,
    idempotency_key: str = Header(..., alias="Idempotency-Key", min_length=1, max_length=255),
    db: Session = Depends(get_db),
):
    """Creates a booking in the 'held' state."""
    if not idempotency_key.strip():
        raise HTTPException(status_code=422, detail="Idempotency-Key must not be blank")

    existing = find_booking_by_idempotency_key(db, data.business_id, idempotency_key)
    if existing is not None:
        if matches_booking_request(existing, data):
            return existing
        raise HTTPException(
            status_code=409,
            detail="Idempotency-Key was already used for a different booking request",
        )

    check_references(db, data.business_id, data.technician_id, data.job_id)
    booking = Bookings(
        **data.model_dump(),
        status="held",
        idempotency_key=idempotency_key,
    )
    db.add(booking)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if getattr(exc.orig, "pgcode", None) == "23505":
            winner = find_booking_by_idempotency_key(db, data.business_id, idempotency_key)
            if winner is not None:
                if matches_booking_request(winner, data):
                    return winner
                raise HTTPException(
                    status_code=409,
                    detail="Idempotency-Key was already used for a different booking request",
                )
        if getattr(exc.orig, "pgcode", None) in CONFLICT_PGCODES:
            raise HTTPException(
                status_code=409,
                detail="Booking conflicts with an existing booking",
            )
        raise
    db.refresh(booking)
    return booking


@router.get("", response_model=list[BookingResponse])
def list_bookings(
    business_id: int,  # Week 2: replaced by the token's business
    technician_id: int | None = None,
    status: BookingStatus | None = None,
    starts_after: AwareDatetime | None = None,
    starts_before: AwareDatetime | None = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    stmt = select(Bookings).where(Bookings.business_id == business_id)
    if technician_id is not None:
        stmt = stmt.where(Bookings.technician_id == technician_id)
    if status is not None:
        stmt = stmt.where(Bookings.status == status)
    if starts_after is not None:
        stmt = stmt.where(Bookings.start_time >= starts_after)
    if starts_before is not None:
        stmt = stmt.where(Bookings.start_time < starts_before)
    stmt = stmt.order_by(Bookings.start_time).limit(limit).offset(offset)
    return db.scalars(stmt).all()


@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking(booking_id: int, db: Session = Depends(get_db)):
    return get_booking_or_404(db, booking_id)


# @router.patch("/{booking_id}", response_model=BookingResponse)
# def update_booking(booking_id: int, data: BookingUpdate, db: Session = Depends(get_db)):
#     """Reschedule or reassign a booking."""
#     booking = get_booking_or_404(db, booking_id)
#     if booking.status == "cancelled":
#         raise HTTPException(status_code=409, detail="Cancelled bookings cannot be changed")

#     changes = {k: v for k, v in data.model_dump(exclude_unset=True).items() if v is not None}
#     new_start = changes.get("start_time", booking.start_time)
#     new_end = changes.get("end_time", booking.end_time)
#     if new_end <= new_start:
#         raise HTTPException(status_code=422, detail="end_time must be after start_time")
#     if "technician_id" in changes:
#         check_references(db, booking.business_id, changes["technician_id"], booking.job_id)

#     for field, value in changes.items():
#         setattr(booking, field, value)
#     commit_or_409(db)
#     db.refresh(booking)
#     return booking


@router.post("/{booking_id}/confirm", response_model=BookingResponse)
def confirm_booking(booking_id: int, db: Session = Depends(get_db)):
    return change_status(db, booking_id, {"held"}, "confirmed")


@router.post("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(booking_id: int, db: Session = Depends(get_db)):
    return change_status(db, booking_id, {"held", "confirmed"}, "cancelled")


@router.delete("/{booking_id}", status_code=204)
def delete_booking(booking_id: int, db: Session = Depends(get_db)):
    """Hard delete. In the normal flow, use /cancel instead."""
    booking = get_booking_or_404(db, booking_id)
    db.delete(booking)
    db.commit()