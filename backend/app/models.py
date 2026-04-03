from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from app.database import Base

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    message = Column(String, nullable=False)
    category = Column(String, index=True)
    priority = Column(String, index=True)
    keywords = Column(String)  # Stored as comma-separated string
    urgency_signals = Column(String) # Stored as comma-separated string
    confidence_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
