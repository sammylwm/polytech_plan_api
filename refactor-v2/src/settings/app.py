import logging
from typing import Literal

from pydantic import BaseModel


class LoggingConfig(BaseModel):
    level_name: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    @property
    def level(self) -> int:
        return logging.getLevelNamesMapping()[self.level_name]


class AppConfig(BaseModel):
    debug: bool = True
    host: str = "localhost"
    port: int = 8000
    environment: Literal["development", "testing", "production"] = "development"

    logging: LoggingConfig = LoggingConfig()
