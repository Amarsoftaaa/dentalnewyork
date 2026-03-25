from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import AvailabilityOut
from app.services.availability import get_available_slots

router = APIRouter(prefix="/api/availability", tags=["availability"])


@router.get("", response_model=AvailabilityOut)
def get_availability(
    dentist_id: int = Query(...),
    service_id: int = Query(...),
    date: date = Query(...),
    db: Session = Depends(get_db),
):
    slots = get_available_slots(db, dentist_id, date, service_id)
    return AvailabilityOut(dentist_id=dentist_id, date=date, slots=slots)
