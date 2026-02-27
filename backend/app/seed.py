import os
from sqlalchemy.orm import Session
from datetime import date, timedelta
from .models import Company, Opportunity, OpportunityType, User
from .auth import hash_password

def seed_database(db: Session):
    # Check if companies already exist
    if db.query(Company).first():
        print("Database already seeded.")
        return

    print("Seeding demo data into database...")

    # Insert Demo User
    demo_user = User(
        name="Demo Student",
        email="demo@campustrack.com",
        password_hash=hash_password("password123")
    )
    db.add(demo_user)
    db.commit()
    db.refresh(demo_user)

    # Insert Companies
    c1 = Company(name="Google", location="Mountain View, CA", website="https://google.com")
    c2 = Company(name="Microsoft", location="Redmond, WA", website="https://microsoft.com")
    c3 = Company(name="Amazon", location="Seattle, WA", website="https://amazon.com")
    c4 = Company(name="Stripe", location="San Francisco, CA", website="https://stripe.com")

    db.add_all([c1, c2, c3, c4])
    db.commit()

    # Insert Opportunities
    db.add(Opportunity(
        company_id=c1.id,
        role_title="Software Engineering Intern",
        type=OpportunityType.INTERNSHIP,
        stipend_ctc="$9000/mo",
        eligibility="Graduating in 2025",
        link="https://careers.google.com",
        deadline=date.today() + timedelta(days=30)
    ))

    db.add(Opportunity(
        company_id=c2.id,
        role_title="New Grad SDE",
        type=OpportunityType.FULLTIME,
        stipend_ctc="$150,000",
        eligibility="Graduating in 2024",
        link="https://careers.microsoft.com",
        deadline=date.today() + timedelta(days=15)
    ))

    db.add(Opportunity(
        company_id=c4.id,
        role_title="Backend Engineer",
        type=OpportunityType.FULLTIME,
        stipend_ctc="$160,000",
        eligibility="Open to all",
        link="https://stripe.com/jobs",
        deadline=date.today() + timedelta(days=5)
    ))

    db.commit()
    print("Demo data successfully seeded! Login with demo@campustrack.com / password123")
