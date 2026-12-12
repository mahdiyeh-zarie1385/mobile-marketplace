"""Application configuration. Secrets and environment-specific values come from env vars."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    jwt_secret: str
    jwt_issuer: str
    jwt_audience: str
    access_token_ttl_seconds: int
    rate_limit_per_minute: int
    database_url: str
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    toman_rate_eur: str = "60000"
    toman_rate_usd: str = "55000"
    toman_rate_jpy: str = "400"


def load_settings() -> Settings:
    return Settings(
        jwt_secret=os.getenv(
            "JWT_SECRET", "dev-only-secret-change-before-production-please"
        ),
        jwt_issuer=os.getenv("JWT_ISSUER", "marketplace"),
        jwt_audience=os.getenv("JWT_AUDIENCE", "marketplace-clients"),
        access_token_ttl_seconds=int(os.getenv("ACCESS_TOKEN_TTL_SECONDS", "900")),
        rate_limit_per_minute=int(os.getenv("RATE_LIMIT_PER_MINUTE", "10")),
        database_url=os.getenv("DATABASE_URL", "sqlite:///./marketplace.db"),
        gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
        toman_rate_eur=os.getenv("TOMAN_RATE_EUR", "60000"),
        toman_rate_usd=os.getenv("TOMAN_RATE_USD", "55000"),
        toman_rate_jpy=os.getenv("TOMAN_RATE_JPY", "400"),
    )
