from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import func
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.security import decode_access_token

router = APIRouter(prefix="/tickets", tags=["tickets"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


def current_username(token: str = Depends(oauth2_scheme)) -> str:
    return decode_access_token(token)


@router.post("", response_model=schemas.TicketOut, status_code=status.HTTP_201_CREATED)
def create_ticket(payload: schemas.TicketCreate, db: Session = Depends(get_db), username: str = Depends(current_username)):
    ticket = models.Ticket(
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        created_by=username,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("", response_model=list[schemas.TicketOut])
def list_tickets(db: Session = Depends(get_db), _: str = Depends(current_username)):
    return db.query(models.Ticket).order_by(models.Ticket.id.desc()).all()


@router.get("/summary", response_model=schemas.TicketSummaryOut)
def tickets_summary(db: Session = Depends(get_db), _: str = Depends(current_username)):
    total = db.query(func.count(models.Ticket.id)).scalar() or 0

    status_rows = (
        db.query(models.Ticket.status, func.count(models.Ticket.id))
        .group_by(models.Ticket.status)
        .all()
    )
    priority_rows = (
        db.query(models.Ticket.priority, func.count(models.Ticket.id))
        .group_by(models.Ticket.priority)
        .all()
    )

    return schemas.TicketSummaryOut(
        total=total,
        by_status={status: count for status, count in status_rows},
        by_priority={priority: count for priority, count in priority_rows},
    )


@router.get("/{ticket_id}", response_model=schemas.TicketOut)
def get_ticket(ticket_id: int, db: Session = Depends(get_db), _: str = Depends(current_username)):
    ticket = db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.patch("/{ticket_id}", response_model=schemas.TicketOut)
def update_ticket(ticket_id: int, payload: schemas.TicketUpdate, db: Session = Depends(get_db), _: str = Depends(current_username)):
    ticket = db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    data = payload.model_dump(exclude_none=True)
    for key, value in data.items():
        setattr(ticket, key, value)

    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(ticket_id: int, db: Session = Depends(get_db), _: str = Depends(current_username)):
    ticket = db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    db.delete(ticket)
    db.commit()
    return None
