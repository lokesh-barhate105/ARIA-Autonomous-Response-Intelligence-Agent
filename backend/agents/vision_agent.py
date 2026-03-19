"""
Vision Agent - analyzes simulated sensor/camera data and emits detection events
"""
import asyncio
import json
import logging
from agents.base import BaseAgent
from agents.event_bus import Event

logger = logging.getLogger(__name__)


class VisionAgent(BaseAgent):
    """
    Subscribes to raw sensor data, uses Gemini to interpret what's happening
    in the scene, and emits structured detection events.
    """

    def __init__(self, event_bus):
        super().__init__("VisionAgent", event_bus)
        self.inbox = event_bus.subscribe("sensor_data")

    async def run(self):
        while self.running:
            try:
                event = await asyncio.wait_for(self.inbox.get(), timeout=1.0)
                data = event.payload

                prompt = f"""You are a crisis vision AI analyzing sensor data from a disaster scene.

Sensor snapshot:
- Drones active: {len([d for d in data.get('drones', []) if d['status'] == 'active'])} / {len(data.get('drones', []))}
- Weather: {json.dumps(data.get('weather', [{}])[0], indent=2)}
- Emergency calls: {json.dumps(data.get('emergency_calls', []), indent=2)}
- Victims detected: {len(data.get('victims', []))}
- Scenario: {data.get('scenario', 'unknown')}

Respond in JSON only with this structure:
{{
  "severity": "low|medium|high|critical",
  "active_threats": ["list of identified threats"],
  "victim_count_estimate": <number>,
  "recommended_focus_area": "brief description",
  "confidence": 0.0-1.0
}}"""

                result_text = await self.think(prompt)

                # Strip markdown code fences if present
                clean = result_text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                try:
                    result = json.loads(clean)
                except json.JSONDecodeError:
                    result = {"raw": result_text, "parse_error": True}

                logger.info(f"[VisionAgent] Detection: severity={result.get('severity')}, victims~{result.get('victim_count_estimate')}")

                await self.event_bus.publish(Event(
                    type="vision_result",
                    source=self.name,
                    payload=result
                ))

            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"[VisionAgent] error: {e}")
