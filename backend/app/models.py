import enum
from datetime import datetime, date

from sqlalchemy import (
    Column, Integer, String, Text, Date, DateTime, Boolean,
    ForeignKey, Enum, JSON, Float,
)
from sqlalchemy.orm import relationship
from .database import Base


class StageEnum(str, enum.Enum):
    APPLIED = "Applied"
    ONLINE_TEST = "Online Test"
    INTERVIEW = "Interview"
    OFFER = "Offer"
    REJECTED = "Rejected"


class OpportunityType(str, enum.Enum):
    INTERNSHIP = "internship"
    FULLTIME = "fulltime"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    applications = relationship("Application", back_populates="user", cascade="all, delete-orphan")
    reminders = relationship("Reminder", back_populates="user", cascade="all, delete-orphan")


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    location = Column(String(200), nullable=True)
    website = Column(String(500), nullable=True)

    opportunities = relationship("Opportunity", back_populates="company", cascade="all, delete-orphan")


class Opportunity(Base):
    __tablename__ = "opportunities"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    role_title = Column(String(200), nullable=False)
    type = Column(Enum(OpportunityType), nullable=False, default=OpportunityType.FULLTIME)
    stipend_ctc = Column(String(100), nullable=True)
    eligibility = Column(Text, nullable=True)
    link = Column(String(500), nullable=True)
    deadline = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    company = relationship("Company", back_populates="opportunities")
    applications = relationship("Application", back_populates="opportunity", cascade="all, delete-orphan")


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    opportunity_id = Column(Integer, ForeignKey("opportunities.id", ondelete="CASCADE"), nullable=False)
    stage = Column(Enum(StageEnum), nullable=False, default=StageEnum.APPLIED)
    applied_on = Column(Date, default=date.today)
    last_update = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    next_step_date = Column(Date, nullable=True)
    notes = Column(Text, nullable=True)
    status_history = Column(JSON, default=list)

    user = relationship("User", back_populates="applications")
    opportunity = relationship("Opportunity", back_populates="applications")
    reminders = relationship("Reminder", back_populates="application", cascade="all, delete-orphan")


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    application_id = Column(Integer, ForeignKey("applications.id", ondelete="CASCADE"), nullable=False)
    remind_at = Column(DateTime, nullable=False)
    message = Column(Text, nullable=False)
    is_done = Column(Boolean, default=False)

    user = relationship("User", back_populates="reminders")
    application = relationship("Application", back_populates="reminders")
