"""
Route Planning Agent - calculates optimal response routes
"""
import asyncio
import json
import logging
from agents.base import BaseAgent
from agents.event_bus import Event

logger = logging.getLogger(__name__)


class RouteAgent(BaseAgent):
    """
    Subscribes to triage results, uses Gemini to plan optimal
    routing for emergency vehicles given road conditions.
    """

    def __init__(self, event_bus):
        super().__init__("RouteAgent", event_bus)
        self.inbox = event_bus.subscribe("triage_result")

    async def run(self):
        while self.running:
            try:
                event = await asyncio.wait_for(self.inbox.get(), timeout=1.0)
                triage = event.payload

                prompt = f"""You are a route planning AI for emergency response.

Triage report:
- Priority: {triage.get('triage_priority')}
- Ambulances needed: {triage.get('ambulances_deployed')}
- Medical teams: {triage.get('medical_teams_deployed')}
- Helicopter: {triage.get('helicopter_needed')}
- Estimated casualties: {triage.get('estimated_casualties')}

Road conditions: 2 main roads blocked due to disaster. 3 alternate routes available.
Nearest hospital: 4.2 km. Secondary hospital: 8.7 km.

Respond in JSON only:
{{
  "primary_route": "description of best route",
  "alternate_route": "backup route",
  "estimated_arrival_minutes": <number>,
  "blocked_roads": ["list"],
  "drone_support_needed": true|false,
  "routing_notes": "brief notes"
}}"""

                result_text = await self.think(prompt)
                clean = result_text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                try:
                    result = json.loads(clean)
                except json.JSONDecodeError:
                    result = {"raw": result_text, "parse_error": True}

                logger.info(f"[RouteAgent] ETA: {result.get('estimated_arrival_minutes')} min via {result.get('primary_route', '')[:40]}")

                await self.event_bus.publish(Event(
                    type="route_result",
                    source=self.name,
                    payload=result
                ))

            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"[RouteAgent] error: {e}")
