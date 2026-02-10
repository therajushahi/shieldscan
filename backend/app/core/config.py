import logging
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)

_INSECURE_SECRETS = {
    "dev-secret-key-change-in-production",
}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Application
    app_name: str = "ShieldScan"
    environment: str = "development"
    debug: bool = False

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # Database
    database_url: str = "postgresql+asyncpg://shieldscan:shieldscan_dev_password@localhost:5432/shieldscan"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Security
    secret_key: str = "dev-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # CORS
    cors_origins: str = "http://localhost:3000"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]

    # Scanner
    scan_timeout_seconds: int = 120
    max_concurrent_scans: int = 5
    scan_rate_limit: str = "10/hour"
    check_timeout_seconds: int = 10

    # Stripe
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""
    stripe_price_id: str = ""

    # Billing
    free_tier_monthly_scan_limit: int = 3

    def validate_production_secrets(self) -> None:
        if self.environment == "development":
            return
        errors = []
        if self.secret_key in _INSECURE_SECRETS:
            errors.append("SECRET_KEY is set to an insecure default")
        if "shieldscan_dev_password" in self.database_url:
            errors.append("DATABASE_URL contains default dev credentials")
        if errors:
            raise ValueError(
                f"Insecure configuration for environment '{self.environment}': "
                + "; ".join(errors)
            )


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    s.validate_production_secrets()
    return s


settings = get_settings()
