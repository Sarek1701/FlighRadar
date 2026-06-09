from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI()

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static",
)


@app.get("/favicon.ico")
async def favicon():
    return FileResponse(BASE_DIR / "favicon.ico")


@app.get("/")
async def index():
    return FileResponse(BASE_DIR / "index.html")
