"""API endpoint to trigger a data migration."""
from fastapi import APIRouter
from app.schemas import MigrationRequest, MigrationResponse
from app.services.migrator import MigrationRunner

router = APIRouter(prefix="/migrations", tags=["Migrations"])


@router.post("/run", response_model=MigrationResponse)
def run_migration(request: MigrationRequest):
    """Trigger a data migration from a source CSV file."""
    runner = MigrationRunner(
        source_file=request.source_file,
        migration_name=request.migration_name,
        dry_run=request.dry_run,
    )
    results = runner.run()
    return results
