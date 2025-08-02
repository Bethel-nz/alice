# config.py
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Manages all application settings."""
    # LLM Configuration
    LLM_PROVIDER: str = "ollama"

    # Ollama Specific
    MODEL_NAME: str = "llama3.2:3b"
    OLLAMA_BASE_URL: str = "http://localhost:11434/v1"
    OLLAMA_API_KEY: str = "ollama"

    # Open Interpreter Configuration
    INTERPRETER_AUTO_RUN: bool = False

    # Speech Service (Kokoro TTS)
    TTS_LANG_CODE: str = 'a'
    TTS_VOICE: str = 'af_heart'
    ENABLE_TTS: bool = True

    # Conversation Context
    MAX_CONTEXT_MESSAGES: int = 10

# Create a single settings instance to be imported by other modules
settings = Settings() 