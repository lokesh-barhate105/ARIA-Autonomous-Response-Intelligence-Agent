"""
Orchestrator - manages agent lifecycle and aggregates final response plans
"""
import asyncio
import logging
from typing import Dict, Any
from agents.event_bus import EventBus, Event
from agents.vision_agent import VisionAgent
from agents.medical_agent import MedicalAgent
from agents.route_agent import RouteAgent
from simulation.data_simulator import MasterSimulator

logger = logging.getLogger(__name__)

# State machine states
IDLE = "idle"
RUNNING = "running"
STOPPED = "stopped"


class Orchestrator:
    """
    Spins up all agents, feeds sensor data into the pipeline,
    and collects the final response plan from route results.

    Pipeline: sensor_data → VisionAgent → MedicalAgent → RouteAgent → response_plan
    """

    def __init__(self):
        self.event_bus = EventBus()
        self.state = IDLE
        self.latest_plan: Dict[str, Any] = {}

        # Agents
        self.vision = VisionAgent(self.event_bus)
        self.medical = MedicalAgent(self.event_bus)
        self.route = RouteAgent(self.event_bus)

        # Subscribe to final output
        self._plan_queue = self.event_bus.subscribe("route_result")

    async def start(self, scenario: str = "flood", parameters: dict = None):
        """Start all agents and the simulation feed."""
        if self.state == RUNNING:
            return

        self.state = RUNNING
        self.simulator = MasterSimulator(scenario=scenario)
        self.simulator.start(parameters or {})

        # Launch agents as background tasks
        self._tasks = [
            asyncio.create_task(self.vision.start(), name="vision"),
            asyncio.create_task(self.medical.start(), name="medical"),
            asyncio.create_task(self.route.start(), name="route"),
            asyncio.create_task(self._feed_loop(), name="feed"),
            asyncio.create_task(self._collect_plans(), name="collector"),
        ]

        logger.info(f"[Orchestrator] started — scenario={scenario}")

    async def stop(self):
        self.state = STOPPED
        self.vision.running = False
        self.medical.running = False
        self.route.running = False
        for task in getattr(self, "_tasks", []):
            task.cancel()
        logger.info("[Orchestrator] stopped")

    async def _feed_loop(self):
        """Push simulated sensor data into the pipeline every 30 seconds."""
        while self.state == RUNNING:
            state = self.simulator.step(dt=5.0)
            # Remove numpy array (video frame) — not JSON serializable
            state.pop("video_frame", None)
            await self.event_bus.publish(Event(
                type="sensor_data",
                source="simulator",
                payload=state
            ))
            await asyncio.sleep(30)

    async def _collect_plans(self):
        """Collect final route/response plans and store latest."""
        while self.state == RUNNING:
            try:
                event = await asyncio.wait_for(self._plan_queue.get(), timeout=1.0)
                self.latest_plan = {
                    "timestamp": event.timestamp,
                    "response_plan": event.payload,
                }
                logger.info(f"[Orchestrator] new plan ready: ETA {event.payload.get('estimated_arrival_minutes')} min")
            except asyncio.TimeoutError:
                continue

    def get_status(self) -> Dict[str, Any]:
        return {
            "state": self.state,
            "agents": {
                "vision": self.vision.running,
                "medical": self.medical.running,
                "route": self.route.running,
            },
            "latest_plan": self.latest_plan,
        }


# Singleton
orchestrator = Orchestrator()
