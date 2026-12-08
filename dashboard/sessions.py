from starlette.middleware.sessions import SessionMiddleware

from dashboard.config import DASHBOARD_SECRET_KEY, SESSION_COOKIE_NAME


def add_session_middleware(app) -> None:
    """Configure signed-cookie sessions for the dashboard."""
    app.add_middleware(
        SessionMiddleware,
        secret_key=DASHBOARD_SECRET_KEY,
        session_cookie=SESSION_COOKIE_NAME,
        same_site="lax",
        https_only=True,
    )
