from fastapi import APIRouter, Depends

from dashboard.dependencies import require_login


router = APIRouter(prefix="/vps", tags=["VPS"])


@router.get("/")
async def list_user_vps(
    account_id: int = Depends(require_login),
) -> dict:
    """
    VPS listing endpoint placeholder.

    Database ownership checks and LXC integration will be added
    after the dashboard and bot database schemas are connected.
    """
    return {
        "account_id": account_id,
        "vps": [],
        "message": "VPS database integration is not configured yet.",
    }
