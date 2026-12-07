from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

from settings.app import AppConfig
from settings.core import CoreConfig

CURRENT_DIR = Path(__file__).resolve().parent
ENVS_DIR = CURRENT_DIR / "envs"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(
            ENVS_DIR / "template.env",
            ENVS_DIR / ".env",
        ),  # можно по умолчанию поставить значения в template.env и не переопределять в .env
        env_prefix="APP__",
        env_nested_delimiter="__",
    )
    app: AppConfig = AppConfig()
    core: CoreConfig = CoreConfig()


settings = Settings()
