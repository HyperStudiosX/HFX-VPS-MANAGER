import sqlite3

from fastapi import APIRouter, Depends, HTTPException, status

from dashboard import database
from dashboard.dependencies import require_admin
from dashboard.schemas import CreateAccountRequest
from dashboard.security import hash_password


router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/accounts")
async def list_accounts(
    admin_id: int = Depends(require_admin),
) -> list[dict]:
    with database.get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, username, email, role, created_at
            FROM dashboard_accounts
            ORDER BY id
            """
        ).fetchall()

    return [dict(row) for row in rows]


@router.post("/accounts", status_code=status.HTTP_201_CREATED)
async def create_account(
    payload: CreateAccountRequest,
    admin_id: int = Depends(require_admin),
) -> dict:
    try:
        account_id = database.create_account(
            username=payload.username,
            email=payload.email,
            password_hash=hash_password(payload.password),
            role="user",
        )
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email is already registered.",
        )

    return {
        "message": "Account created.",
        "account_id": account_id,
    }
