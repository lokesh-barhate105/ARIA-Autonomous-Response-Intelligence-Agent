"""
Base Agent - all agents inherit from this
"""
import asyncio
import logging
from abc import ABC, abstractmethod
from google import genai
from core.config import settings

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Base class for all crisis response agents.
    Each agent runs as an independent async task, reads from an
    input queue, reasons via Gemini, and writes results to an output queue.
    """

    def __init__(self, name: str, event_bus):
        self.name = name
        self.event_bus = event_bus
        self.running = False
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)

    async def think(self, prompt: str) -> str:
        """Send a prompt to Gemini and return the response text, with retry on rate limit."""
        for attempt in range(3):
            try:
                response = await asyncio.to_thread(
                    self.client.models.generate_content,
                    model=settings.GEMINI_MODEL,
                    contents=prompt,
                )
                return response.text
            except Exception as e:
                msg = str(e)
                if "429" in msg and attempt < 2:
                    wait = 30 * (attempt + 1)
                    logger.warning(f"[{self.name}] Rate limited, retrying in {wait}s...")
                    await asyncio.sleep(wait)
                else:
                    logger.error(f"[{self.name}] Gemini error: {e}")
                    return f"ERROR: {e}"

    async def start(self):
        self.running = True
        logger.info(f"[{self.name}] started")
        await self.run()

    async def stop(self):
        self.running = False
        logger.info(f"[{self.name}] stopped")

    @abstractmethod
    async def run(self):
        """Main agent loop — must be implemented by subclasses."""
        ...
