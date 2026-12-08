from fastapi import APIRouter, HTTPException, Request, status

from dashboard import database
from dashboard.schemas import LoginRequest
from dashboard.security import verify_password


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login")
async def login(payload: LoginRequest, request: Request) -> dict:
    account = database.get_account_by_email(payload.email)

    if account is None or not verify_password(
        payload.password,
        account["password_hash"],
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    # Requires SessionMiddleware to be configured in dashboard/app.py.
    request.session["account_id"] = account["id"]
    request.session["role"] = account["role"]

    return {
        "message": "Login successful.",
        "account": {
            "id": account["id"],
            "username": account["username"],
            "email": account["email"],
            "role": account["role"],
        },
    }


@router.post("/logout")
async def logout(request: Request) -> dict:
    request.session.clear()
    return {"message": "Logged out."}


@router.get("/me")
async def current_account(request: Request) -> dict:
    account_id = request.session.get("account_id")

    if account_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated.",
        )

    return {
        "account_id": account_id,
        "role": request.session.get("role", "user"),
    }
