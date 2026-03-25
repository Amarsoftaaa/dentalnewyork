from __future__ import annotations

import uuid
from datetime import date, time, datetime
from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, EmailStr, field_validator, model_validator

from app.models import BookingStatus


# ── Service ────────────────────────────────────────────────────────────────────

class ServiceBase(BaseModel):
    name: str
    description: Optional[str] = None
    duration_minutes: int
    price: Decimal
    icon_name: Optional[str] = None
    category: Optional[str] = None


class ServiceOut(ServiceBase):
    id: int
    is_active: bool

    model_config = {"from_attributes": True}


# ── Dentist ────────────────────────────────────────────────────────────────────

class DentistBase(BaseModel):
    full_name: str
    title: Optional[str] = None
    bio: Optional[str] = None
    photo_url: Optional[str] = None


class DentistOut(DentistBase):
    id: int
    is_active: bool
    services: List[ServiceOut] = []

    model_config = {"from_attributes": True}


# ── Availability ───────────────────────────────────────────────────────────────

class TimeSlot(BaseModel):
    start: time
    end: time
    label: str          # "09:00 AM"


class AvailabilityRequest(BaseModel):
    dentist_id: int
    date: date
    service_id: int


class AvailabilityOut(BaseModel):
    dentist_id: int
    date: date
    slots: List[TimeSlot]


# ── Booking ────────────────────────────────────────────────────────────────────

class BookingCreate(BaseModel):
    service_id: int
    dentist_id: int
    patient_name: str
    patient_email: EmailStr
    patient_phone: Optional[str] = None
    notes: Optional[str] = None
    appointment_date: date
    start_time: time

    @field_validator("appointment_date")
    @classmethod
    def date_not_in_past(cls, v: date) -> date:
        from datetime import date as dt_date
        if v < dt_date.today():
            raise ValueError("Appointment date cannot be in the past")
        return v


class BookingOut(BaseModel):
    id: int
    token: uuid.UUID
    service: ServiceOut
    dentist: DentistOut
    patient_name: str
    patient_email: str
    patient_phone: Optional[str]
    notes: Optional[str]
    appointment_date: date
    start_time: time
    end_time: time
    status: BookingStatus
    created_at: datetime
    confirmed_at: Optional[datetime]
    cancelled_at: Optional[datetime]

    model_config = {"from_attributes": True}


class BookingStatusOut(BaseModel):
    token: uuid.UUID
    status: BookingStatus
    message: str
