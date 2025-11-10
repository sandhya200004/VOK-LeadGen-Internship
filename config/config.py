"""
Centralized configuration management for VOK LeadGen.

Uses pydantic-settings for type-safe configuration from environment variables.
"""

from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, validator


class DatabaseSettings(BaseSettings):
    """Database configuration."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    url: str = Field(default="postgresql://postgres:password@localhost:5432/vok_leadgen", alias="DATABASE_URL")
    echo: bool = Field(default=False)
    pool_size: int = Field(default=5)
    max_overflow: int = Field(default=10)


class RedisSettings(BaseSettings):
    """Redis configuration."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")


class AuthSettings(BaseSettings):
    """Authentication configuration."""
    
    secret_key: str = Field(default="dev-secret-key-change-in-production", alias="SECRET_KEY")
    algorithm: str = Field(default="HS256", alias="ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(default=7, alias="REFRESH_TOKEN_EXPIRE_DAYS")


class ScraperSettings(BaseSettings):
    """Scraper configuration."""
    
    delay_min: int = Field(default=2, alias="SCRAPER_DELAY_MIN")
    delay_max: int = Field(default=5, alias="SCRAPER_DELAY_MAX")
    max_retries: int = Field(default=3, alias="SCRAPER_MAX_RETRIES")
    timeout: int = Field(default=30, alias="SCRAPER_TIMEOUT")
    user_agent: str = Field(
        default="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        alias="SCRAPER_USER_AGENT"
    )
    
    # LinkedIn credentials (optional)
    linkedin_email: str = Field(default="", alias="LINKEDIN_EMAIL")
    linkedin_password: str = Field(default="", alias="LINKEDIN_PASSWORD")
    
    # Instagram credentials (optional)
    instagram_username: str = Field(default="", alias="INSTAGRAM_USERNAME")
    instagram_password: str = Field(default="", alias="INSTAGRAM_PASSWORD")


class EmailSettings(BaseSettings):
    """Email and SMTP configuration."""
    
    smtp_host: str = Field(default="smtp.gmail.com", alias="SMTP_HOST")
    smtp_port: int = Field(default=587, alias="SMTP_PORT")
    smtp_user: str = Field(default="", alias="SMTP_USER")
    smtp_password: str = Field(default="", alias="SMTP_PASSWORD")
    smtp_from_email: str = Field(default="noreply@triversesolutions.com", alias="SMTP_FROM_EMAIL")
    smtp_from_name: str = Field(default="Triverse Solutions LeadGen", alias="SMTP_FROM_NAME")
    
    rate_limit_per_hour: int = Field(default=50, alias="EMAIL_RATE_LIMIT_PER_HOUR")
    batch_size: int = Field(default=10, alias="EMAIL_BATCH_SIZE")


class EnrichmentSettings(BaseSettings):
    """Email enrichment API configuration."""
    
    hunter_api_key: str = Field(default="", alias="HUNTER_API_KEY")
    snov_api_key: str = Field(default="", alias="SNOV_API_KEY")
    apollo_api_key: str = Field(default="", alias="APOLLO_API_KEY")
    mailshake_api_key: str = Field(default="", alias="MAILSHAKE_API_KEY")
    lemlist_api_key: str = Field(default="", alias="LEMLIST_API_KEY")


class AppSettings(BaseSettings):
    """General application settings."""
    
    app_name: str = Field(default="Triverse Solutions LeadGen", alias="APP_NAME")
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    debug: bool = Field(default=True, alias="DEBUG")
    
    cors_origins: List[str] = Field(
        default=["http://localhost:3000"],
        alias="CORS_ORIGINS"
    )
    frontend_url: str = Field(default="http://localhost:3000", alias="FRONTEND_URL")
    
    @validator("cors_origins", pre=True)
    def parse_cors_origins(cls, v):
        """Parse comma-separated CORS origins."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v


class Settings(BaseSettings):
    """Main settings class combining all configuration."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Sub-settings - initialized with default_factory
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    auth: AuthSettings = Field(default_factory=AuthSettings)
    scraper: ScraperSettings = Field(default_factory=ScraperSettings)
    email: EmailSettings = Field(default_factory=EmailSettings)
    enrichment: EnrichmentSettings = Field(default_factory=EnrichmentSettings)
    app: AppSettings = Field(default_factory=AppSettings)


# Global settings instance
settings = Settings()
