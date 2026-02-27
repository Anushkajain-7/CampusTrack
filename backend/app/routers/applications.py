from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Application, Opportunity, User
from ..schemas import ApplicationCreate, ApplicationUpdate, StageUpdate, ApplicationOut
from ..auth import get_current_user

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.get("/", response_model=List[ApplicationOut])
def list_applications(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return (
        db.query(Application)
        .filter(Application.user_id == user.id)
        .options(joinedload(Application.opportunity).joinedload(Opportunity.company))
        .order_by(Application.last_update.desc())
        .all()
    )


@router.get("/{app_id}", response_model=ApplicationOut)
def get_application(
    app_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    app = (
        db.query(Application)
        .filter(Application.id == app_id, Application.user_id == user.id)
        .options(joinedload(Application.opportunity).joinedload(Opportunity.company))
        .first()
    )
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return app


@router.post("/", response_model=ApplicationOut)
def create_application(
    data: ApplicationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if not db.query(Opportunity).filter(Opportunity.id == data.opportunity_id).first():
        raise HTTPException(status_code=404, detail="Opportunity not found")

    app_data = data.model_dump()
    app_data["user_id"] = user.id
    if not app_data.get("applied_on"):
        from datetime import date
        app_data["applied_on"] = date.today()

    app_data["status_history"] = [
        {"stage": app_data["stage"].value, "date": str(datetime.utcnow()), "notes": app_data.get("notes", "")}
    ]

    application = Application(**app_data)
    db.add(application)
    db.commit()
    db.refresh(application)
    return (
        db.query(Application)
        .filter(Application.id == application.id)
        .options(joinedload(Application.opportunity).joinedload(Opportunity.company))
        .first()
    )


@router.put("/{app_id}", response_model=ApplicationOut)
def update_application(
    app_id: int,
    data: ApplicationUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    app = db.query(Application).filter(Application.id == app_id, Application.user_id == user.id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    update_data = data.model_dump(exclude_unset=True)

    if "stage" in update_data:
        history = list(app.status_history or [])
        history.append({
            "stage": update_data["stage"].value,
            "date": str(datetime.utcnow()),
            "notes": update_data.get("notes", ""),
        })
        app.status_history = history

    for key, val in update_data.items():
        setattr(app, key, val)

    app.last_update = datetime.utcnow()
    db.commit()
    db.refresh(app)
    return (
        db.query(Application)
        .filter(Application.id == app.id)
        .options(joinedload(Application.opportunity).joinedload(Opportunity.company))
        .first()
    )


@router.put("/{app_id}/stage", response_model=ApplicationOut)
def update_stage(
    app_id: int,
    data: StageUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    app = db.query(Application).filter(Application.id == app_id, Application.user_id == user.id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    history = list(app.status_history or [])
    history.append({
        "stage": data.stage.value,
        "date": str(datetime.utcnow()),
        "notes": data.notes or "",
    })
    app.status_history = history
    app.stage = data.stage
    app.last_update = datetime.utcnow()
    if data.notes:
        app.notes = data.notes

    db.commit()
    db.refresh(app)
    return (
        db.query(Application)
        .filter(Application.id == app.id)
        .options(joinedload(Application.opportunity).joinedload(Opportunity.company))
        .first()
    )


@router.delete("/{app_id}")
def delete_application(
    app_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    app = db.query(Application).filter(Application.id == app_id, Application.user_id == user.id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    db.delete(app)
    db.commit()
    return {"detail": "Application deleted"}
