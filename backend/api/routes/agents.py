"""
Agent API routes
"""
from fastapi import APIRouter
from agents.orchestrator import orchestrator

router = APIRouter()


@router.get("/status")
async def get_agent_status():
    """Get current status of all agents and latest response plan."""
    return orchestrator.get_status()


@router.post("/start")
async def start_agents(scenario: str = "flood", rainfall_increase: int = 0, failed_drones: int = 0):
    """Start the agent pipeline with a given scenario."""
    params = {}
    if rainfall_increase:
        params["rainfall_increase"] = rainfall_increase
    if failed_drones:
        params["failed_drones"] = failed_drones
    await orchestrator.start(scenario=scenario, parameters=params)
    return {"message": f"Agents started for scenario: {scenario}"}


@router.post("/stop")
async def stop_agents():
    """Stop all agents."""
    await orchestrator.stop()
    return {"message": "Agents stopped"}
