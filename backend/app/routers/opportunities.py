from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Opportunity, Company
from ..schemas import OpportunityCreate, OpportunityUpdate, OpportunityOut
from ..auth import get_current_user

router = APIRouter(prefix="/opportunities", tags=["Opportunities"])


@router.get("/", response_model=List[OpportunityOut])
def list_opportunities(db: Session = Depends(get_db)):
    return (
        db.query(Opportunity)
        .options(joinedload(Opportunity.company))
        .order_by(Opportunity.deadline.asc().nullslast())
        .all()
    )


@router.get("/{opp_id}", response_model=OpportunityOut)
def get_opportunity(opp_id: int, db: Session = Depends(get_db)):
    opp = (
        db.query(Opportunity)
        .options(joinedload(Opportunity.company))
        .filter(Opportunity.id == opp_id)
        .first()
    )
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return opp


@router.post("/", response_model=OpportunityOut)
def create_opportunity(data: OpportunityCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    # Verify company exists
    if not db.query(Company).filter(Company.id == data.company_id).first():
        raise HTTPException(status_code=404, detail="Company not found")

    opp = Opportunity(**data.model_dump())
    db.add(opp)
    db.commit()
    db.refresh(opp)
    # Reload with company relationship
    return (
        db.query(Opportunity)
        .options(joinedload(Opportunity.company))
        .filter(Opportunity.id == opp.id)
        .first()
    )


@router.put("/{opp_id}", response_model=OpportunityOut)
def update_opportunity(opp_id: int, data: OpportunityUpdate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    opp = db.query(Opportunity).filter(Opportunity.id == opp_id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    for key, val in data.model_dump(exclude_unset=True).items():
        setattr(opp, key, val)
    db.commit()
    db.refresh(opp)
    return (
        db.query(Opportunity)
        .options(joinedload(Opportunity.company))
        .filter(Opportunity.id == opp.id)
        .first()
    )


@router.delete("/{opp_id}")
def delete_opportunity(opp_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    opp = db.query(Opportunity).filter(Opportunity.id == opp_id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    db.delete(opp)
    db.commit()
    return {"detail": "Opportunity deleted"}
