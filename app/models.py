"""ORM Models — each class maps to a database table."""
from sqlalchemy import Column, Integer, String, DateTime, Numeric, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class Client(Base):
    """clients table — a Zenskar customer being onboarded."""
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True)
    external_id = Column(String(255), unique=True, nullable=False)
    name = Column(String(500), nullable=False)
    email = Column(String(255))
    currency = Column(String(3), default="USD")
    status = Column(String(50), default="active")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    invoices = relationship("Invoice", back_populates="client")
    migration_logs = relationship("MigrationLog", back_populates="client")


class Invoice(Base):
    """invoices table — billing invoices tied to a client."""
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True)
    external_id = Column(String(255), unique=True, nullable=False)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    currency = Column(String(3), default="USD")
    status = Column(String(50), default="draft")
    description = Column(Text)
    issued_at = Column(DateTime)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    client = relationship("Client", back_populates="invoices")


class MigrationLog(Base):
    """migration_log table — tracks migration status per record for idempotency."""
    __tablename__ = "migration_log"

    id = Column(Integer, primary_key=True)
    migration_name = Column(String(100), nullable=False)
    source_id = Column(String(255), nullable=False)
    entity_type = Column(String(50), nullable=False)
    status = Column(String(20), nullable=False)
    target_id = Column(Integer, ForeignKey("clients.id"), nullable=True)
    error_message = Column(Text)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    client = relationship("Client", back_populates="migration_logs")

    __table_args__ = (
        UniqueConstraint('migration_name', 'source_id', 'entity_type', name='uq_migration_log'),
    )
