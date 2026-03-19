"""
Event Bus - shared async message passing between agents
"""
import asyncio
from typing import Dict, List
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Event:
    type: str          # e.g. "sensor_data", "vision_result", "triage_result", "route_result"
    source: str        # agent name that emitted it
    payload: dict = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())


class EventBus:
    """
    Simple pub/sub event bus using asyncio queues.
    Agents subscribe to event types and receive matching events.
    """

    def __init__(self):
        self._subscribers: Dict[str, List[asyncio.Queue]] = {}

    def subscribe(self, event_type: str) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue()
        self._subscribers.setdefault(event_type, []).append(queue)
        return queue

    async def publish(self, event: Event):
        queues = self._subscribers.get(event.type, [])
        for q in queues:
            await q.put(event)

    async def publish_many(self, events: List[Event]):
        for event in events:
            await self.publish(event)
