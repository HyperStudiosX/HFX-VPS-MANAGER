from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from dashboard import database
from dashboard.config import DASHBOARD_HOST, DASHBOARD_PORT
from dashboard.routes import api_router
from dashboard.session import add_session_middleware


BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="HFX VPS MANAGER",
    version="1.0.0",
)

add_session_middleware(app)

app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static",
)

app.include_router(api_router)


@app.on_event("startup")
async def startup() -> None:
    database.initialize_dashboard_database()


@app.get("/", include_in_schema=False)
async def dashboard_home(request: Request):
    if request.session.get("account_id") is None:
        return RedirectResponse("/login", status_code=303)

    return FileResponse(TEMPLATES_DIR / "dashboard.html")


@app.get("/login", include_in_schema=False)
async def login_page():
    return FileResponse(TEMPLATES_DIR / "login.html")


@app.get("/admin", include_in_schema=False)
async def admin_page(request: Request):
    if request.session.get("account_id") is None:
        return RedirectResponse("/login", status_code=303)

    if request.session.get("role") != "admin":
        return FileResponse(TEMPLATES_DIR / "error.html", status_code=403)

    return FileResponse(TEMPLATES_DIR / "admin.html")


@app.get("/vps", include_in_schema=False)
async def vps_page(request: Request):
    if request.session.get("account_id") is None:
        return RedirectResponse("/login", status_code=303)

    return FileResponse(TEMPLATES_DIR / "vps.html")


@app.get("/health")
async def health_check() -> dict:
    return {"status": "ok", "service": "HFX VPS MANAGER dashboard"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "dashboard.app:app",
        host=DASHBOARD_HOST,
        port=DASHBOARD_PORT,
        reload=False,
    )
