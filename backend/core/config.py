"""
Configuration Management
"""
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # App
    APP_NAME: str = "ARIA"
    DEBUG: bool = True
    
    # API
    API_V1_PREFIX: str = "/api"
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3001"]
    
    # Database (defaults to SQLite for easy local dev)
    DATABASE_URL: str = "sqlite+aiosqlite:///./crisis.db"
    
    # AI Models
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.0-flash-lite"
    
    # Simulation
    MAX_SIMULATION_TIME: int = 300  # seconds
    SIMULATION_STEP_SIZE: float = 0.1  # seconds
    
    # WebSocket
    WS_HEARTBEAT_INTERVAL: int = 30
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }

settings = Settings()
