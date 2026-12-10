"""FastAPI app for the refunds service and its demo web page."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from payments.api.refunds import router as refunds_router

WEB_DIR = Path(__file__).resolve().parent.parent / "web"

app = FastAPI(title="FinTechCo Refunds")
app.include_router(refunds_router)


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}
