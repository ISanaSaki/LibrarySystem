from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api.router import api_router
from pathlib import Path

app = FastAPI(title="Library System")
app.include_router(api_router,prefix="/api")

frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
