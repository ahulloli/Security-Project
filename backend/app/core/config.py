from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://secops:secops_secret@localhost:5432/secops_db"
    elasticsearch_url: str = "http://localhost:9200"
    secret_key: str = "dev-secret-key-change-in-prod"

    # Detection thresholds
    failed_login_threshold: int = 5
    failed_login_window_seconds: int = 300
    impossible_travel_min_speed_kmh: float = 900.0  # faster than a plane = suspicious

    class Config:
        env_file = ".env"


settings = Settings()
