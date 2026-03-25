from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Dentist, dentist_services
from app.schemas import DentistOut

router = APIRouter(prefix="/api/dentists", tags=["dentists"])


@router.get("", response_model=List[DentistOut])
def list_dentists(
    service_id: Optional[int] = Query(None, description="Filter dentists who offer this service"),
    db: Session = Depends(get_db),
):
    q = db.query(Dentist).options(joinedload(Dentist.services)).filter(Dentist.is_active == True)
    if service_id:
        q = q.filter(Dentist.services.any(id=service_id))
    return q.order_by(Dentist.full_name).all()


@router.get("/{dentist_id}", response_model=DentistOut)
def get_dentist(dentist_id: int, db: Session = Depends(get_db)):
    dentist = (
        db.query(Dentist)
        .options(joinedload(Dentist.services))
        .filter(Dentist.id == dentist_id, Dentist.is_active == True)
        .first()
    )
    if not dentist:
        raise HTTPException(status_code=404, detail="Dentist not found")
    return dentist
