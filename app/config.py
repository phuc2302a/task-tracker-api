from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    app_name: str = "Task & Habit Tracker API"
    db_path: str = "tasks.db"

    model_config = SettingsConfigDict(
        env_prefix="TASK_",
        env_file=".env",
        extra="ignore",
    )


def get_settings() -> Settings:
    """Return a Settings instance."""
    return Settings()
