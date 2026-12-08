import os


DASHBOARD_HOST = os.getenv("DASHBOARD_HOST", "127.0.0.1")
DASHBOARD_PORT = int(os.getenv("DASHBOARD_PORT", "8000"))

DASHBOARD_SECRET_KEY = os.getenv("DASHBOARD_SECRET_KEY", "")
SESSION_COOKIE_NAME = "hfx_vps_manager_session"

if not DASHBOARD_SECRET_KEY:
    raise RuntimeError(
        "DASHBOARD_SECRET_KEY is missing. Set it in your .env file."
    )
