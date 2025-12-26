from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings.
    """
    PROVIDER_TIMEOUT_SECONDS: int = 30
    PROVIDER_MAX_RETRIES: int = 3
    CACHE_TTL_SECONDS: int = 300
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

settings = Settings()
