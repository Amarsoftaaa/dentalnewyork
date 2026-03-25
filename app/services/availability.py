from datetime import date, time, timedelta, datetime
from typing import List

from sqlalchemy.orm import Session

from app.config import settings
from app.models import Booking, BookingStatus, Service
from app.schemas import TimeSlot


def _time_to_minutes(t: time) -> int:
    return t.hour * 60 + t.minute


def _minutes_to_time(m: int) -> time:
    return time(hour=m // 60, minute=m % 60)


def get_available_slots(
    db: Session,
    dentist_id: int,
    appointment_date: date,
    service_id: int,
) -> List[TimeSlot]:
    service = db.query(Service).filter(Service.id == service_id).first()
    if not service:
        return []

    duration = service.duration_minutes
    interval = settings.SLOT_INTERVAL_MINUTES
    work_start = settings.WORK_START_HOUR * 60   # in minutes from midnight
    work_end = settings.WORK_END_HOUR * 60

    # Fetch existing bookings that block the calendar
    active_statuses = [BookingStatus.pending, BookingStatus.confirmed]
    existing: List[Booking] = (
        db.query(Booking)
        .filter(
            Booking.dentist_id == dentist_id,
            Booking.appointment_date == appointment_date,
            Booking.status.in_(active_statuses),
        )
        .all()
    )

    blocked: List[tuple[int, int]] = [
        (_time_to_minutes(b.start_time), _time_to_minutes(b.end_time))
        for b in existing
    ]

    # If booking for today, only show future slots (add 30-min buffer)
    now_minutes = None
    if appointment_date == date.today():
        now = datetime.now()
        now_minutes = now.hour * 60 + now.minute + 30

    slots: List[TimeSlot] = []
    cursor = work_start
    while cursor + duration <= work_end:
        slot_end = cursor + duration

        # Skip past slots for today
        if now_minutes and cursor < now_minutes:
            cursor += interval
            continue

        # Check collision with existing bookings
        overlap = any(
            cursor < end and slot_end > start
            for start, end in blocked
        )
        if not overlap:
            start_t = _minutes_to_time(cursor)
            end_t = _minutes_to_time(slot_end)
            # Pure-Python formatting — no strftime locale issues on any OS
            h, m = start_t.hour, start_t.minute
            ampm = "AM" if h < 12 else "PM"
            h12 = h % 12 or 12
            label = f"{h12}:{m:02d} {ampm}"

            slots.append(TimeSlot(start=start_t, end=end_t, label=label))

        cursor += interval

    return slots
