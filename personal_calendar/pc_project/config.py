import base64
import os
import uuid
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

from pc_project.loguru_config import AppLogger

logger = AppLogger().get_logger()

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    SECRET_KEY: str = os.getenv("DJANGO_SECRET_KEY", "django-insecure-default")
    DEBUG: bool = os.getenv("DJANGO_DEBUG", "False").lower() == "true"
    ALLOWED_HOSTS: list = [
        h.strip()
        for h in os.getenv("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    ]
    DATABASE_URL: str = os.getenv("DJANGO_DATABASE_URL", "sqlite:///db.sqlite3")
    LOG_LEVEL: str = os.getenv("DJANGO_LOG_LEVEL", "DEBUG")
    LOG_TO_FILE: bool = os.getenv("DJANGO_LOG_TO_FILE", "False").lower() == "true"
    EMAIL_BACKEND: str = os.getenv(
        "DJANGO_EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend"
    )
    AUTH_KEY: str = os.getenv("GIGACHAT_AUTH_KEY", "")
    AUTH_URL: str = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
    API_URL: str = "https://api.giga.chat/v1/chat/completions"
    CLIENT_ID: str = os.getenv("GIGACHAT_CLIENT_ID", "")
    CLIENT_SECRET: str = os.getenv("GIGACHAT_CLIENT_SECRET", "")

    model_config = SettingsConfigDict(
        extra='ignore',          # нестрогое: игнорируем лишние env-переменные
    )

    def get_auth_header(self) -> dict[str, str]:
        credentials = f"{self.CLIENT_ID}:{self.CLIENT_SECRET}"
        logger.info(f"{credentials=}")
        encoded = base64.b64encode(credentials.encode()).decode()
        return {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
            "RqUID": str(uuid.uuid4()),
            "Authorization": f"Basic {encoded}",
        }

    def get_auth_payload(self):
        return {
            "grant_type": "client_credentials",
            "scope": "GIGACHAT_API_PERS",
        }


settings = Settings()
