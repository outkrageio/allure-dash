from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://postgres:postgres@localhost:5432/allure_dash"

    # Application
    app_name: str = "Allure Dashboard"
    debug: bool = False

    # Storage
    attachment_storage_path: str = "./data/attachments"
    max_upload_size_mb: int = 100

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()
