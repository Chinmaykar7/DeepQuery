"""Application configuration using pydantic-settings."""

from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    groq_api_key: str = ""
    google_api_key: str = ""
    tavily_api_key: str = ""
    chat_model: str = "llama-3.3-70b-versatile"
    embedding_model: str = "gemini-embedding-001"
    vectorstore_path: str = "./data/vectorstore"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
