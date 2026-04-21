"""Central configuration — loads from environment variables."""
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://app:password@localhost:5432/onboarding_db"
)
APP_NAME = "Client Onboarding API"
APP_VERSION = "1.0.0"
