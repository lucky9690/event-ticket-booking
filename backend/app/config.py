from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, loaded from environment variables or the .env file."""

    mongodb_url: str
    database_name: str = "event_booking"
    test_database_name: str = "event_booking_test"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()