from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict

from ..database import get_db
from ..models import Application, Opportunity, Company, User
from ..schemas import AnalyticsOut, StageCount, MonthlyCount, CompanyCount
from ..auth import get_current_user

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/", response_model=AnalyticsOut)
def get_analytics(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    # Base query for user's applications
    base_query = db.query(Application).filter(Application.user_id == user.id)

    # Core stats
    total = base_query.count()
    offers = base_query.filter(Application.stage == "Offer").count()
    rejected = base_query.filter(Application.stage == "Rejected").count()
    in_progress = total - offers - rejected

    # Stage distribution
    stage_counts = (
        db.query(Application.stage, func.count(Application.id))
        .filter(Application.user_id == user.id)
        .group_by(Application.stage)
        .all()
    )
    stage_distribution = [{"stage": s.value if hasattr(s, 'value') else s, "count": c} for s, c in stage_counts]

    # Applications by month
    monthly_data = (
        db.query(
            func.strftime('%Y-%m', Application.applied_on).label('month'),
            func.count(Application.id)
        )
        .filter(Application.user_id == user.id, Application.applied_on.isnot(None))
        .group_by('month')
        .order_by('month')
        .all()
    )
    monthly_applications = [{"month": str(m), "count": c} for m, c in monthly_data if m]

    # Top companies
    top_com_data = (
        db.query(Company.name, func.count(Application.id))
        .join(Opportunity, Application.opportunity_id == Opportunity.id)
        .join(Company, Opportunity.company_id == Company.id)
        .filter(Application.user_id == user.id)
        .group_by(Company.name)
        .order_by(func.count(Application.id).desc())
        .limit(5)
        .all()
    )
    top_companies = [{"company": n, "count": c} for n, c in top_com_data]

    return AnalyticsOut(
        total=total,
        in_progress=in_progress,
        offers=offers,
        rejected=rejected,
        stage_distribution=stage_distribution,
        monthly_applications=monthly_applications,
        top_companies=top_companies,
    )
