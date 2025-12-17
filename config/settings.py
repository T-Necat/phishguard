"""
PhishGuard Configuration Settings
"""
import os
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv

# Load .env file if it exists
env_path = Path(".env")
if env_path.exists():
    load_dotenv(env_path)


class Settings:
    """Application configuration settings"""
    
    # LM Studio Configuration
    LM_STUDIO_URL: str = os.getenv("LM_STUDIO_URL", "http://localhost:12345/v1")
    LM_STUDIO_MODEL: str = os.getenv("LM_STUDIO_MODEL", "qwen/qwen3-vl-30b")
    
    # Generation Parameters
    LM_STUDIO_TEMPERATURE: float = float(os.getenv("LM_STUDIO_TEMPERATURE", "0.2"))
    LM_STUDIO_MAX_TOKENS: int = int(os.getenv("LM_STUDIO_MAX_TOKENS", "512"))
    LM_STUDIO_STREAM: bool = os.getenv("LM_STUDIO_STREAM", "false").lower() == "true"
    
    # Advanced Model Parameters
    TOP_P: float = float(os.getenv("LM_STUDIO_TOP_P", "0.9"))
    FREQUENCY_PENALTY: float = float(os.getenv("LM_STUDIO_FREQUENCY_PENALTY", "0.0"))
    PRESENCE_PENALTY: float = float(os.getenv("LM_STUDIO_PRESENCE_PENALTY", "0.0"))
    
    # Request Configuration
    REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "120"))  # seconds
    
    # Application Settings
    APP_TITLE: str = "PhishGuard: AI-Powered Email Phishing Detection"
    APP_ICON: str = "🛡️"
    
    # Dataset Configuration
    DATASET_DIR: str = os.getenv("DATASET_DIR", "datasets/phishguard_test_100")
    
    # Supported Image Formats
    SUPPORTED_IMAGE_FORMATS: list = ["png", "jpg", "jpeg"]
    MAX_IMAGE_SIZE_MB: int = int(os.getenv("MAX_IMAGE_SIZE_MB", "10"))
    
    # Backward compatibility aliases
    @property
    def LM_STUDIO_BASE_URL(self) -> str:
        """Backward compatibility for LM_STUDIO_BASE_URL"""
        return self.LM_STUDIO_URL
    
    @property
    def MODEL_NAME(self) -> str:
        """Backward compatibility for MODEL_NAME"""
        return self.LM_STUDIO_MODEL
    
    @property
    def DEFAULT_TEMPERATURE(self) -> float:
        """Backward compatibility for DEFAULT_TEMPERATURE"""
        return self.LM_STUDIO_TEMPERATURE
    
    @property
    def MAX_TOKENS(self) -> int:
        """Backward compatibility for MAX_TOKENS"""
        return self.LM_STUDIO_MAX_TOKENS


settings = Settings()

