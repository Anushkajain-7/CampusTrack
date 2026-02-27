import os
import contextlib
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine, SessionLocal
from .seed import seed_database
from .routers import auth, companies, opportunities, applications, reminders, analytics


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    
    # Seed data if enabled
    if os.getenv("SEED_DEMO", "false").lower() == "true":
        db = SessionLocal()
        try:
            seed_database(db)
        finally:
            db.close()
            
    yield
    # Shutdown logic (if any)
    print("Shutting down FastAPI application...")


app = FastAPI(
    title="CampusTrack API",
    description="Backend API for Campus Placement & Internship Tracker",
    version="1.0.0",
    lifespan=lifespan
)

# Allow CORS since Flask might make direct API calls via Javascript in browser, 
# although in our architecture Flask primarily proxies calls server-side.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(companies.router)
app.include_router(opportunities.router)
app.include_router(applications.router)
app.include_router(reminders.router)
app.include_router(analytics.router)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "campustrack-backend"}
