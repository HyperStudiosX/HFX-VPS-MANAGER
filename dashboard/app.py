from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from dashboard.config import DASHBOARD_HOST, DASHBOARD_PORT


app = FastAPI(
    title="HFX VPS MANAGER",
    version="1.0.0",
)


@app.get("/", response_class=HTMLResponse)
async def dashboard_home() -> str:
    return """
    <!doctype html>
    <html lang="en">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>HFX VPS MANAGER</title>
    </head>
    <body>
        <main>
            <h1>HFX VPS MANAGER</h1>
            <p>Dashboard is running.</p>
        </main>
    </body>
    </html>
    """


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "dashboard.app:app",
        host=DASHBOARD_HOST,
        port=DASHBOARD_PORT,
        reload=False,
    )
