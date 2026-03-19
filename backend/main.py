"""
Crisis Simulation Platform - Main API Server
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
import asyncio
import json

from api.routes import agents, simulation
from core.config import settings
from core.database import init_db
from agents.orchestrator import orchestrator
from agents.event_bus import Event


# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.append(ws)

    def disconnect(self, ws: WebSocket):
        self.active.remove(ws)

    async def broadcast(self, message: str):
        for ws in list(self.active):
            try:
                await ws.send_text(message)
            except Exception:
                self.disconnect(ws)


manager = ConnectionManager()


async def _ws_broadcast_loop():
    """Push latest agent plan to all WebSocket clients every 3 seconds."""
    while True:
        status = orchestrator.get_status()
        await manager.broadcast(json.dumps(status))
        await asyncio.sleep(3)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    asyncio.create_task(_ws_broadcast_loop())
    print("ARIA started")
    yield
    await orchestrator.stop()
    print("Shutting down...")


app = FastAPI(
    title="ARIA — Autonomous Response & Intelligence Agent",
    description="Multi-Agent Crisis Response System powered by Gemini",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agents.router, prefix="/api/agents", tags=["Agents"])
app.include_router(simulation.router, prefix="/api/simulation", tags=["Simulation"])


@app.get("/")
async def root():
    return {"message": "ARIA — Autonomous Response & Intelligence Agent", "version": "2.0.0", "status": "operational"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Real-time agent status stream."""
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()  # keep alive
    except WebSocketDisconnect:
        manager.disconnect(websocket)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
