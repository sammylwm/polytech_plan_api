from pathlib import Path

from pydantic_core import CoreConfig
from pydantic_settings import BaseSettings, SettingsConfigDict

from settings.app import AppConfig

env_path = Path(__file__).parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(env_path))
    app: AppConfig = AppConfig()
    core: CoreConfig = CoreConfig()


settings = Settings()
