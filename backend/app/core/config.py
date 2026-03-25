"""
Family Simulation AI - Core Configuration
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""

    # App
    app_name: str = "Family Simulation AI"
    debug: bool = True

    # Database
    database_url: str = "postgresql+asyncpg://user:password@localhost:5432/family_sim"
    redis_url: str = "redis://localhost:6379/0"

    # LLM Configuration
    llm_provider: str = "openai"  # openai, anthropic, deepseek
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    deepseek_api_key: Optional[str] = None

    # Model settings
    gpt_model: str = "gpt-4o"
    embedding_model: str = "text-embedding-3-small"

    # Vector Database
    vector_db_provider: str = "chroma"  # chroma, milvus
    chroma_persist_directory: str = "./data/chroma"

    # Agent Configuration
    max_dialogue_turns: int = 5
    simulation_timeout: int = 300

    class Config:
        env_file = ".env"
        extra = "allow"


settings = Settings()
