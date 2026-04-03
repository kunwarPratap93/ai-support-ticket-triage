from sqlalchemy.orm import Session
from app.models import Ticket
from app.schemas import TicketCreate
from app.analyzer.nlp import analyze_ticket

def process_and_create_ticket(db: Session, ticket_in: TicketCreate):
    analysis_result = analyze_ticket(ticket_in.message)
    
    db_ticket = Ticket(
        message=ticket_in.message,
        category=analysis_result["category"],
        priority=analysis_result["priority"],
        keywords=",".join(analysis_result["keywords"]),
        urgency_signals=",".join(analysis_result["urgency_signals"]),
        confidence_score=analysis_result["confidence_score"]
    )
    
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    
    return db_ticket

def get_all_tickets(db: Session):
    return db.query(Ticket).order_by(Ticket.created_at.desc()).all()
