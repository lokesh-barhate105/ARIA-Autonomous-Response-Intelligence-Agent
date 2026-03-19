"""
Simulation API routes
"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, List
from agents.orchestrator import orchestrator

router = APIRouter()


class SimulationRequest(BaseModel):
    scenario: str = "flood"
    rainfall_increase: Optional[int] = 0
    blocked_roads: Optional[List[str]] = []
    failed_drones: Optional[int] = 0


@router.post("/run")
async def run_simulation(req: SimulationRequest):
    """Start a simulation scenario and kick off the agent pipeline."""
    params = {
        "rainfall_increase": req.rainfall_increase,
        "blocked_roads": req.blocked_roads,
        "failed_drones": req.failed_drones,
    }
    await orchestrator.start(scenario=req.scenario, parameters=params)
    return {"message": f"Simulation started", "scenario": req.scenario, "parameters": params}


@router.get("/status")
async def simulation_status():
    """Get current simulation + agent status."""
    return orchestrator.get_status()


@router.post("/stop")
async def stop_simulation():
    await orchestrator.stop()
    return {"message": "Simulation stopped"}
