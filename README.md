# ARIA — Autonomous Response & Intelligence Agent

An AI-powered crisis management system where autonomous agents coordinate disaster response in real time, powered by Google Gemini.

## How it works

Simulated sensor data (drones, weather, traffic, emergency calls) flows through a pipeline of three AI agents:

```
Simulator → VisionAgent → MedicalAgent → RouteAgent → Response Plan
```

- `VisionAgent` — analyzes the scene, estimates severity and victim count
- `MedicalAgent` — performs triage, allocates ambulances and medical teams
- `RouteAgent` — plans optimal routes around blockages and gives ETA

Each agent calls Gemini to reason over live simulated data. They communicate through an async event bus. The orchestrator manages their lifecycle and streams the latest response plan over WebSocket every 3 seconds.

## Project Structure

```
backend/
├── agents/
│   ├── base.py           # Base agent with Gemini integration + retry logic
│   ├── vision_agent.py   # Scene analysis agent
│   ├── medical_agent.py  # Triage and resource allocation agent
│   ├── route_agent.py    # Route planning agent
│   ├── orchestrator.py   # Agent lifecycle + event pipeline manager
│   └── event_bus.py      # Async pub/sub event bus
├── api/routes/
│   ├── agents.py         # Agent control endpoints
│   └── simulation.py     # Simulation trigger endpoints
├── core/
│   ├── config.py         # Settings (loads from .env)
│   └── database.py       # SQLAlchemy models + SQLite/Postgres
├── simulation/
│   └── data_simulator.py # Simulates drones, weather, traffic, cameras
└── main.py               # FastAPI app + WebSocket broadcast
```

## Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
pip install -r requirements.txt
```

Create `backend/.env`:
```
GEMINI_API_KEY=your_key_here
DATABASE_URL=sqlite+aiosqlite:///./crisis.db
DEBUG=true
```

Get a free Gemini API key at https://aistudio.google.com

## Run

```bash
cd backend
python -m uvicorn main:app --port 8000
```

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/simulation/run` | Start a scenario |
| GET | `/api/agents/status` | Get agent status + latest response plan |
| POST | `/api/agents/stop` | Stop all agents |
| WS | `/ws` | Real-time status stream (pushes every 3s) |

### Start a flood scenario
```bash
curl -X POST http://localhost:8000/api/simulation/run \
  -H "Content-Type: application/json" \
  -d '{"scenario": "flood", "rainfall_increase": 30, "failed_drones": 2}'
```

## Scenarios

### Scenario 1 — Urban Flood with Drone Failures
Heavy rainfall causes rising water levels across the city. 2 drones are offline, limiting aerial coverage. The VisionAgent detects a high victim concentration near the flood boundary. MedicalAgent escalates to `immediate` triage and deploys all available ambulances. RouteAgent reroutes emergency vehicles away from submerged roads and calculates the fastest dry path to the nearest hospital.

```bash
{"scenario": "flood", "rainfall_increase": 30, "failed_drones": 2}
```

---

### Scenario 2 — Wildfire with Road Blockages
A fast-moving fire cuts off two major roads. The VisionAgent identifies multiple fire hotspots and estimates casualties in surrounding structures. MedicalAgent requests helicopter support due to road inaccessibility. RouteAgent switches to alternate highway routes and flags drone support needed for real-time fire perimeter tracking.

```bash
{"scenario": "fire", "blocked_roads": ["road_3", "road_7"], "failed_drones": 1}
```

---

### Scenario 3 — Multi-Hazard: Flood + Fire
Simultaneous flooding and fire events overwhelm standard response capacity. The agent pipeline processes both threat streams, with VisionAgent flagging `critical` severity. MedicalAgent splits resources between burn victims and flood rescues. RouteAgent generates two independent routing plans and marks drone support as essential for coordination.

```bash
{"scenario": "flood", "rainfall_increase": 50, "blocked_roads": ["road_1", "road_5"], "failed_drones": 3}
```

## Stack

- Python 3.10+
- FastAPI + WebSocket
- Google Gemini 2.0 Flash (free tier)
- SQLite (local) / PostgreSQL (prod)
- Async agent pipeline with pub/sub event bus
