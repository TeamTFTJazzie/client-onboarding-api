"""
Complete ETL Migration Runner.
Idempotent, error-tolerant, auditable, with reconciliation.
"""
import csv
import logging
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy import text
from app.database import engine

logger = logging.getLogger(__name__)


class MigrationRunner:
    """Runs Extract → Validate → Transform → Load → Reconcile pipeline."""

    def __init__(self, source_file: str, migration_name: str, dry_run: bool = False):
        self.source_file = source_file
        self.migration_name = migration_name
        self.dry_run = dry_run
        self.stats = {
            "extracted": 0, "transformed": 0,
            "loaded": 0, "skipped": 0, "failed": 0,
        }
        self.errors = []

    def run(self) -> dict:
        """Execute the full migration pipeline."""
        logger.info("=== STARTING MIGRATION '%s' | dry_run=%s ===",
                     self.migration_name, self.dry_run)

        raw_records = self._extract()
        self.stats["extracted"] = len(raw_records)
        logger.info("Extracted %d records", len(raw_records))

        self._validate_source(raw_records)

        for record in raw_records:
            try:
                source_id = record.get("id", "UNKNOWN")
                if self._already_migrated(source_id):
                    self.stats["skipped"] += 1
                    continue

                transformed = self._transform(record)
                self.stats["transformed"] += 1

                if not self.dry_run:
                    target_id = self._load(transformed)
                    self._log_result(source_id, "client", "success", target_id=target_id)
                    self.stats["loaded"] += 1
                else:
                    self.stats["loaded"] += 1

            except Exception as e:
                logger.error("FAILED record '%s': %s", record.get("id"), e)
                self.errors.append({"source_id": record.get("id"), "error": str(e)})
                if not self.dry_run:
                    self._log_result(record.get("id"), "client", "failed", error=str(e))
                self.stats["failed"] += 1

        reconciliation = self._reconcile()
        logger.info("=== MIGRATION COMPLETE === %s", self.stats)
        return {
            "migration_name": self.migration_name,
            "stats": self.stats,
            "reconciliation": reconciliation,
        }

    def _extract(self) -> list[dict]:
        with open(self.source_file, "r", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def _validate_source(self, records: list[dict]) -> list[dict]:
        issues = []
        seen_ids = set()
        for r in records:
            rid = r.get("id", "NO_ID")
            if not r.get("id"):
                issues.append({"record": rid, "issue": "missing_id"})
            elif r["id"] in seen_ids:
                issues.append({"record": rid, "issue": "duplicate_id"})
            seen_ids.add(r.get("id"))
            email = r.get("email", "")
            if email and "@" not in email:
                issues.append({"record": rid, "issue": "invalid_email"})
        for issue in issues:
            logger.warning("Source issue: %s", issue)
        return issues

    def _transform(self, record: dict) -> dict:
        status_map = {
            "active": "ACTIVE", "cancelled": "CANCELLED",
            "paused": "PAUSED", "trial": "TRIAL", "past_due": "PAST_DUE",
        }
        currency = record.get("currency", "USD").upper().strip()
        if len(currency) != 3:
            currency = "USD"
        return {
            "external_id": record["id"].strip(),
            "name": record.get("name", "Unknown").strip(),
            "email": record.get("email", "").strip().lower() or None,
            "status": status_map.get(record.get("status", "").lower(), "ACTIVE"),
            "currency": currency,
        }

    def _load(self, record: dict) -> int:
        with engine.begin() as conn:
            result = conn.execute(text("""
                INSERT INTO clients (external_id, name, email, status, currency)
                VALUES (:external_id, :name, :email, :status, :currency)
                ON CONFLICT (external_id) DO UPDATE SET
                    name = EXCLUDED.name, email = EXCLUDED.email,
                    status = EXCLUDED.status, currency = EXCLUDED.currency
                RETURNING id
            """), record)
            return result.fetchone()[0]

    def _already_migrated(self, source_id: str) -> bool:
        with engine.connect() as conn:
            row = conn.execute(text("""
                SELECT 1 FROM migration_log
                WHERE migration_name = :mname AND source_id = :sid
                  AND entity_type = 'client' AND status = 'success'
            """), {"mname": self.migration_name, "sid": source_id}).fetchone()
            return row is not None

    def _log_result(self, source_id: str, entity_type: str, status: str,
                    target_id: int = None, error: str = None):
        with engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO migration_log
                    (migration_name, source_id, entity_type, status, target_id, error_message)
                VALUES (:mname, :sid, :etype, :status, :tid, :err)
                ON CONFLICT (migration_name, source_id, entity_type)
                DO UPDATE SET status = :status, target_id = :tid, error_message = :err
            """), {"mname": self.migration_name, "sid": source_id,
                   "etype": entity_type, "status": status,
                   "tid": target_id, "err": error})

    def _reconcile(self) -> dict:
        with engine.connect() as conn:
            target_count = conn.execute(text("SELECT COUNT(*) FROM clients")).scalar()
            log_stats = conn.execute(text("""
                SELECT status, COUNT(*) as cnt FROM migration_log
                WHERE migration_name = :mname GROUP BY status
            """), {"mname": self.migration_name}).fetchall()
        log_summary = {row[0]: row[1] for row in log_stats}
        return {
            "source_count": self.stats["extracted"],
            "target_count": target_count,
            "counts_match": self.stats["extracted"] == (self.stats["loaded"] + self.stats["skipped"]),
            "log_summary": log_summary,
        }
