import uuid
from datetime import datetime, date, time

from sqlalchemy import (
    Column, String, Integer, Boolean, Text, Numeric,
    DateTime, Date, Time, ForeignKey, Enum as SAEnum, Table, Uuid
)
from sqlalchemy.orm import relationship
import enum

from app.database import Base


# ── Association table ──────────────────────────────────────────────────────────

dentist_services = Table(
    "dentist_services",
    Base.metadata,
    Column("dentist_id", Integer, ForeignKey("dentists.id", ondelete="CASCADE"), primary_key=True),
    Column("service_id", Integer, ForeignKey("services.id", ondelete="CASCADE"), primary_key=True),
)


# ── Enums ──────────────────────────────────────────────────────────────────────

class BookingStatus(str, enum.Enum):
    pending = "pending"
    confirmed = "confirmed"
    cancelled = "cancelled"
    completed = "completed"


# ── Models ─────────────────────────────────────────────────────────────────────

class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    description = Column(Text, nullable=True)
    duration_minutes = Column(Integer, nullable=False, default=60)
    price = Column(Numeric(10, 2), nullable=False)
    icon_name = Column(String(60), nullable=True)   # heroicon / lucide name
    category = Column(String(60), nullable=True)
    is_active = Column(Boolean, default=True)

    dentists = relationship("Dentist", secondary=dentist_services, back_populates="services")
    bookings = relationship("Booking", back_populates="service")


class Dentist(Base):
    __tablename__ = "dentists"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    title = Column(String(80), nullable=True)        # e.g. "DMD, Cosmetic Specialist"
    bio = Column(Text, nullable=True)
    photo_url = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)

    services = relationship("Service", secondary=dentist_services, back_populates="dentists")
    bookings = relationship("Booking", back_populates="dentist")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    token = Column(Uuid(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False, index=True)

    service_id = Column(Integer, ForeignKey("services.id"), nullable=False)
    dentist_id = Column(Integer, ForeignKey("dentists.id"), nullable=False)

    patient_name = Column(String(120), nullable=False)
    patient_email = Column(String(255), nullable=False)
    patient_phone = Column(String(30), nullable=True)
    notes = Column(Text, nullable=True)

    appointment_date = Column(Date, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)

    status = Column(SAEnum(BookingStatus), default=BookingStatus.pending, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    confirmed_at = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)

    service = relationship("Service", back_populates="bookings")
    dentist = relationship("Dentist", back_populates="bookings")
