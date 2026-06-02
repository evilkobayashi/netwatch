import asyncio
import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
from monitor.scanner import Scanner
from monitor.db import init_db, get_hosts

load_dotenv()

scanner: Scanner | None = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global scanner
    init_db()
    scanner = Scanner(
        subnet=os.getenv("SUBNET", "192.168.1.0/24"),
        interval=int(os.getenv("SCAN_INTERVAL", "30")),
    )
    task = asyncio.create_task(scanner.run())
    yield
    task.cancel()

app = FastAPI(title="netwatch", lifespan=lifespan)

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    with open("templates/dashboard.html") as f:
        return f.read()

@app.get("/api/hosts")
async def hosts():
    return get_hosts()

@app.get("/events")
async def events():
    async def stream():
        while True:
            import json, time
            data = json.dumps(get_hosts())
            yield f"data: {data}\n\n"
            await asyncio.sleep(5)
    return StreamingResponse(stream(), media_type="text/event-stream")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=False)
