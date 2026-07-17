import os
from functools import lru_cache
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "SocialBreaker"
    DEBUG: bool = True
    SECRET_KEY: str = "change-me"
    DATABASE_URL: str = "mysql+pymysql://sb_user:sb_pass123@localhost:3306/social_breaker?charset=utf8mb4"
    REDIS_URL: str = "redis://localhost:6379/0"
    WECHAT_APPID: str = ""
    WECHAT_SECRET: str = ""
    AES_KEY: str = ""
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080
    MOCK_PAYMENT: bool = True
    SCHEDULER_ENABLED: bool = True

    class Config:
        env_file = ".env"
        extra = "ignore"

@lru_cache()
def get_settings() -> Settings:
    return Settings()
