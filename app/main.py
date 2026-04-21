"""FastAPI application entry point. Run: uvicorn app.main:app --reload"""
from fastapi import FastAPI
from app.config import APP_NAME, APP_VERSION
from app.database import engine, Base
from app.routes import clients, migration

app = FastAPI(title=APP_NAME, version=APP_VERSION,
              description="Client onboarding and billing data migration service")


@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=engine)


app.include_router(clients.router)
app.include_router(migration.router)


@app.get("/health")
def health_check():
    return {"status": "healthy", "version": APP_VERSION}
