"""
Medical Triage Agent - prioritizes victims and assigns medical resources
"""
import asyncio
import json
import logging
from agents.base import BaseAgent
from agents.event_bus import Event

logger = logging.getLogger(__name__)


class MedicalAgent(BaseAgent):
    """
    Subscribes to vision results, uses Gemini to perform triage,
    and emits resource allocation decisions.
    """

    def __init__(self, event_bus):
        super().__init__("MedicalAgent", event_bus)
        self.inbox = event_bus.subscribe("vision_result")

    async def run(self):
        while self.running:
            try:
                event = await asyncio.wait_for(self.inbox.get(), timeout=1.0)
                vision = event.payload

                prompt = f"""You are a medical triage AI for disaster response.

Vision report:
- Severity: {vision.get('severity')}
- Estimated victims: {vision.get('victim_count_estimate')}
- Active threats: {vision.get('active_threats', [])}
- Focus area: {vision.get('recommended_focus_area')}

Available resources: 3 ambulances, 2 medical teams, 1 helicopter.

Respond in JSON only:
{{
  "triage_priority": "immediate|delayed|minimal|expectant",
  "ambulances_deployed": <number>,
  "medical_teams_deployed": <number>,
  "helicopter_needed": true|false,
  "estimated_casualties": <number>,
  "treatment_notes": "brief instructions"
}}"""

                result_text = await self.think(prompt)
                clean = result_text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                try:
                    result = json.loads(clean)
                except json.JSONDecodeError:
                    result = {"raw": result_text, "parse_error": True}

                logger.info(f"[MedicalAgent] Triage: {result.get('triage_priority')}, ambulances={result.get('ambulances_deployed')}")

                await self.event_bus.publish(Event(
                    type="triage_result",
                    source=self.name,
                    payload=result
                ))

            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"[MedicalAgent] error: {e}")
