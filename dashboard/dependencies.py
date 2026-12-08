from fastapi import HTTPException, Request, status


def require_login(request: Request) -> int:
    account_id = request.session.get("account_id")

    if account_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Please log in first.",
        )

    return int(account_id)


def require_admin(request: Request) -> int:
    account_id = require_login(request)

    if request.session.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required.",
        )

    return account_id
