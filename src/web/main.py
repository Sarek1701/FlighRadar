import asyncio
import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from planes.planes_struct import airplane_manager
from ADSB.ADSB_struct import ADSB_frame
from contextlib import asynccontextmanager
from SDR.sdr_dump1090 import Dump1090Feeder_async
from sse_starlette.sse import EventSourceResponse

BASE_DIR = Path(__file__).resolve().parent


manager = airplane_manager()  # singleton partagé
@asynccontextmanager
async def lifespan(app: FastAPI):
    feeder = Dump1090Feeder_async(manager)
    feeder.start()
    print("[Startup] Feeder démarré")
    yield
    feeder.stop()

app = FastAPI(lifespan=lifespan)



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

@app.get("/events")
async def sse():
    q = manager.subscribe()
    async def generator():
        try:
            while True:
                try:
                    snapshot = await asyncio.wait_for(q.get(), timeout=15.0)
                    yield {"data": json.dumps(snapshot)}
                except asyncio.TimeoutError:
                    yield {"comment": "keepalive"}
        except asyncio.CancelledError:
            manager.unsubscribe(q)
        finally:
            manager.unsubscribe(q)
    return EventSourceResponse(generator())
