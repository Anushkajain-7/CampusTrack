from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, EmailStr
from enum import Enum


# ── Enums ─────────────────────────────────────────────
class StageEnum(str, Enum):
    APPLIED = "Applied"
    ONLINE_TEST = "Online Test"
    INTERVIEW = "Interview"
    OFFER = "Offer"
    REJECTED = "Rejected"


class OpportunityType(str, Enum):
    INTERNSHIP = "internship"
    FULLTIME = "fulltime"


# ── User ──────────────────────────────────────────────
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ── Company ───────────────────────────────────────────
class CompanyCreate(BaseModel):
    name: str
    location: Optional[str] = None
    website: Optional[str] = None


class CompanyUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    website: Optional[str] = None


class CompanyOut(BaseModel):
    id: int
    name: str
    location: Optional[str] = None
    website: Optional[str] = None

    class Config:
        from_attributes = True


# ── Opportunity ───────────────────────────────────────
class OpportunityCreate(BaseModel):
    company_id: int
    role_title: str
    type: OpportunityType = OpportunityType.FULLTIME
    stipend_ctc: Optional[str] = None
    eligibility: Optional[str] = None
    link: Optional[str] = None
    deadline: Optional[date] = None


class OpportunityUpdate(BaseModel):
    company_id: Optional[int] = None
    role_title: Optional[str] = None
    type: Optional[OpportunityType] = None
    stipend_ctc: Optional[str] = None
    eligibility: Optional[str] = None
    link: Optional[str] = None
    deadline: Optional[date] = None


class OpportunityOut(BaseModel):
    id: int
    company_id: int
    role_title: str
    type: OpportunityType
    stipend_ctc: Optional[str] = None
    eligibility: Optional[str] = None
    link: Optional[str] = None
    deadline: Optional[date] = None
    created_at: datetime
    company: Optional[CompanyOut] = None

    class Config:
        from_attributes = True


# ── Application ──────────────────────────────────────
class ApplicationCreate(BaseModel):
    opportunity_id: int
    stage: StageEnum = StageEnum.APPLIED
    applied_on: Optional[date] = None
    next_step_date: Optional[date] = None
    notes: Optional[str] = None


class ApplicationUpdate(BaseModel):
    stage: Optional[StageEnum] = None
    next_step_date: Optional[date] = None
    notes: Optional[str] = None


class StageUpdate(BaseModel):
    stage: StageEnum
    notes: Optional[str] = None


class ApplicationOut(BaseModel):
    id: int
    user_id: int
    opportunity_id: int
    stage: StageEnum
    applied_on: Optional[date] = None
    last_update: Optional[datetime] = None
    next_step_date: Optional[date] = None
    notes: Optional[str] = None
    status_history: Optional[list] = None
    opportunity: Optional[OpportunityOut] = None

    class Config:
        from_attributes = True


# ── Reminder ─────────────────────────────────────────
class ReminderCreate(BaseModel):
    application_id: int
    remind_at: datetime
    message: str


class ReminderUpdate(BaseModel):
    remind_at: Optional[datetime] = None
    message: Optional[str] = None
    is_done: Optional[bool] = None


class ReminderOut(BaseModel):
    id: int
    user_id: int
    application_id: int
    remind_at: datetime
    message: str
    is_done: bool

    class Config:
        from_attributes = True


# ── Analytics ─────────────────────────────────────────
class StageCount(BaseModel):
    stage: str
    count: int


class MonthlyCount(BaseModel):
    month: str
    count: int


class CompanyCount(BaseModel):
    company: str
    count: int


class AnalyticsOut(BaseModel):
    total: int
    in_progress: int
    offers: int
    rejected: int
    stage_distribution: List[StageCount]
    monthly_applications: List[MonthlyCount]
    top_companies: List[CompanyCount]
