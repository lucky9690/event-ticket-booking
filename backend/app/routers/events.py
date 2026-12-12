from fastapi import APIRouter, Depends, status

from app.dependencies import require_admin

router = APIRouter(prefix="/api", tags=["events"])


@router.post(
    "/events",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_event():
    """Create an event. Admin only. Saving events is not built yet."""
    return {}