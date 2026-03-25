import logging
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session, joinedload, selectinload

logger = logging.getLogger(__name__)

from app.database import get_db
from app.models import Booking, BookingStatus, Dentist, Service
from app.schemas import BookingCreate, BookingOut, BookingStatusOut
from app.services.availability import get_available_slots, _time_to_minutes
from app.services.email_service import send_booking_confirmation, send_cancellation_notice

router = APIRouter(prefix="/api/bookings", tags=["bookings"])
templates = Jinja2Templates(directory="app/templates")


def _get_booking_or_404(token: str, db: Session) -> Booking:
    try:
        token_uuid = uuid.UUID(token)
    except ValueError:
        raise HTTPException(status_code=404, detail="Invalid token")
    booking = (
        db.query(Booking)
        .options(
            joinedload(Booking.service),
            joinedload(Booking.dentist).selectinload(Dentist.services),
        )
        .filter(Booking.token == token_uuid)
        .first()
    )
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking


@router.post("", response_model=BookingOut, status_code=201)
async def create_booking(
    payload: BookingCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    # Validate service and dentist exist
    service = db.query(Service).filter(Service.id == payload.service_id, Service.is_active == True).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    dentist = db.query(Dentist).filter(Dentist.id == payload.dentist_id, Dentist.is_active == True).first()
    if not dentist:
        raise HTTPException(status_code=404, detail="Dentist not found")

    # Check requested slot is in available slots
    available = get_available_slots(db, payload.dentist_id, payload.appointment_date, payload.service_id)
    requested_minutes = _time_to_minutes(payload.start_time)
    slot_match = next(
        (s for s in available if _time_to_minutes(s.start) == requested_minutes),
        None,
    )
    if not slot_match:
        raise HTTPException(status_code=409, detail="The selected time slot is no longer available")

    try:
        booking = Booking(
            service_id=payload.service_id,
            dentist_id=payload.dentist_id,
            patient_name=payload.patient_name,
            patient_email=payload.patient_email,
            patient_phone=payload.patient_phone,
            notes=payload.notes,
            appointment_date=payload.appointment_date,
            start_time=payload.start_time,
            end_time=slot_match.end,
            status=BookingStatus.pending,
        )
        db.add(booking)
        db.commit()
        db.refresh(booking)

        # Reload with all relationships needed for serialization
        booking = _get_booking_or_404(str(booking.token), db)

        background_tasks.add_task(send_booking_confirmation, booking)

        return booking
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Booking creation failed: %s", exc, exc_info=True)
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Booking failed: {exc}")


@router.get("/{token}", response_model=BookingOut)
def get_booking(token: str, db: Session = Depends(get_db)):
    return _get_booking_or_404(token, db)


@router.post("/{token}/confirm", response_model=BookingStatusOut)
def confirm_booking(token: str, db: Session = Depends(get_db)):
    booking = _get_booking_or_404(token, db)

    if booking.status == BookingStatus.confirmed:
        return BookingStatusOut(token=booking.token, status=booking.status, message="Appointment already confirmed.")

    if booking.status == BookingStatus.cancelled:
        raise HTTPException(status_code=400, detail="Cannot confirm a cancelled appointment")

    if booking.status == BookingStatus.completed:
        raise HTTPException(status_code=400, detail="Appointment already completed")

    booking.status = BookingStatus.confirmed
    booking.confirmed_at = datetime.utcnow()
    db.commit()

    return BookingStatusOut(
        token=booking.token,
        status=BookingStatus.confirmed,
        message="Your appointment has been confirmed. See you soon!",
    )


@router.post("/{token}/cancel", response_model=BookingStatusOut)
async def cancel_booking(
    token: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    booking = _get_booking_or_404(token, db)

    if booking.status == BookingStatus.cancelled:
        return BookingStatusOut(token=booking.token, status=booking.status, message="Appointment already cancelled.")

    if booking.status == BookingStatus.completed:
        raise HTTPException(status_code=400, detail="Cannot cancel a completed appointment")

    booking.status = BookingStatus.cancelled
    booking.cancelled_at = datetime.utcnow()
    db.commit()

    # Reload for email
    booking = _get_booking_or_404(token, db)
    background_tasks.add_task(send_cancellation_notice, booking)

    return BookingStatusOut(
        token=booking.token,
        status=BookingStatus.cancelled,
        message="Your appointment has been cancelled. The time slot is now available for others.",
    )
