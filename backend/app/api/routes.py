from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas import TicketCreate, TicketResponse
from app.services.ticket_service import process_and_create_ticket, get_all_tickets

router = APIRouter()

def convert_db_model_to_response(db_ticket):
    return {
        "id": db_ticket.id,
        "message": db_ticket.message,
        "category": db_ticket.category,
        "priority": db_ticket.priority,
        "keywords": [k for k in db_ticket.keywords.split(",") if k] if db_ticket.keywords else [],
        "urgency_signals": [u for u in db_ticket.urgency_signals.split(",") if u] if db_ticket.urgency_signals else [],
        "confidence_score": db_ticket.confidence_score,
        "created_at": db_ticket.created_at
    }

@router.post("/analyze", response_model=TicketResponse)
def analyze_ticket_endpoint(ticket: TicketCreate, db: Session = Depends(get_db)):
        
    db_ticket = process_and_create_ticket(db, ticket)
    return convert_db_model_to_response(db_ticket)

@router.get("/", response_model=List[TicketResponse])
def read_tickets(db: Session = Depends(get_db)):
    tickets = get_all_tickets(db)
    return [convert_db_model_to_response(t) for t in tickets]
