from pydantic import BaseModel, SecretStr
from sqlalchemy import URL


class DatabaseConfig(BaseModel):
    host: str = "localhost"
    port: int = 5432
    user: str = "user"
    password: SecretStr = SecretStr("")
    database: str = "database"

    @property
    def url(self) -> URL:
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.user,
            password=self.password.get_secret_value(),
            host=self.host,
            port=self.port,
            database=self.database,
        )


class AIConfig(BaseModel):
    token: SecretStr = SecretStr("")
    url: str = "https://api.deepseek.com/chat/completions"
    model: str = "deepseek-flash"
    timeout: float = 30.0


class CoreConfig(BaseModel):
    database: DatabaseConfig = DatabaseConfig()
    ai: AIConfig = AIConfig()
