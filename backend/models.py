from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from database import Base


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    location = Column(String(200), nullable=False)

    category = Column(String(100))
    department = Column(String(100))
    priority = Column(String(50))
    risk_score = Column(Integer)
    estimated_solution_time = Column(String(100))

    ai_summary = Column(Text)
    recommended_action = Column(Text)

    image_url = Column(String(300), nullable=True)

    assigned_team = Column(String(150), nullable=True)
    estimated_cost = Column(String(100), nullable=True)

    spam_score = Column(Integer, default=1)
    trust_score = Column(Integer, default=10)
    is_possible_spam = Column(Integer, default=0)

    reporter_ip = Column(String(100), nullable=True)

    status = Column(String(50), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)