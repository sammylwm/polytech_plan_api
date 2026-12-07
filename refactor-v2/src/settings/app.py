from typing import Literal

from pydantic import BaseModel
from pydantic_settings import SettingsConfigDict
from pydantic_settings.main import logging


class LoggingConfig(BaseModel):
    model_config = SettingsConfigDict(env_prefix="LOG_")
    level_name: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    @property
    def level(self) -> int:
        return logging.getLevelNamesMapping()[self.level_name]


class AppConfig(BaseModel):
    model_config = SettingsConfigDict(env_prefix="APP_")
    host: str = "localhost"
    port: int = 8000
    environment: Literal["development", "testing", "production"] = "development"

    logging: LoggingConfig = LoggingConfig()
