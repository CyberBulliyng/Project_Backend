#app/core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/bookstore"
    SECRET_KEY: str = "super-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 дней
    REDIS_URL: str = "redis://localhost:6379/0"
    EMAIL_FROM: str = "noreply@bookstore.com"

    class Config:
        env_file = ".env"

settings = Settings()