from pathlib import Path

from pydantic_core import CoreConfig
from pydantic_settings import BaseSettings, SettingsConfigDict

from settings.app import AppConfig

CURRENT_DIR = Path(__file__).resolve().parent
ENVS_DIR = CURRENT_DIR / "envs"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENVS_DIR / ".env")
    app: AppConfig = AppConfig()
    core: CoreConfig = CoreConfig()


settings = Settings()
