"""Pydantic schemas for API request/response validation."""
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional


class ClientCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=500)
    email: Optional[EmailStr] = None
    external_id: str = Field(..., min_length=1)
    currency: str = Field(default="USD", max_length=3)
    status: str = Field(default="active")


class ClientResponse(BaseModel):
    id: int
    external_id: str
    name: str
    email: Optional[str]
    currency: str
    status: str
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class ClientUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    status: Optional[str] = None


class MigrationRequest(BaseModel):
    migration_name: str = Field(..., example="chargebee_acme_2026_03")
    source_file: str = Field(..., example="sample_data/chargebee_export.csv")
    dry_run: bool = Field(default=False)


class MigrationResponse(BaseModel):
    migration_name: str
    stats: dict
    reconciliation: dict
