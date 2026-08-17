from functools import lru_cache
from typing import List, Optional

from pydantic_settings import BaseSettings, SettingsConfigDict

PROVIDER_LABELS = ["PostgreSQL", "SqlServer", "MySQL", "SQLite", "MongoDB"]

DEFAULT_PORTS = {
    "PostgreSQL": "5432",
    "SqlServer": "1433",
    "MySQL": "3306",
}


def _normalize_provider(value: str) -> str:
    normalized = value.strip()
    for label in PROVIDER_LABELS:
        if normalized.lower() == label.lower():
            return label
    raise ValueError(
        f"Unsupported database provider: {value}. Supported: {', '.join(PROVIDER_LABELS)}"
    )


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "TotalChainEcommerceFastAPI"
    ENVIRONMENT: str = "development"
    PORT: int = 5000
    CORS_ORIGINS: str = "*"
    DEBUG: bool = False

    JWT_SECRET: str = "TotalChain@.net#2025_Dev894267865497r54768356378890567"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24

    DB_PROVIDER: str = "PostgreSQL"
    DB_DATABASE: str = "TotalChainEcommerceFA_DB"
    DB_HOST: str = "localhost"
    DB_PORT: str = ""
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "root"

    DB_POSTGRESQL_URL: Optional[str] = None
    DB_SQLSERVER_URL: Optional[str] = None
    DB_MYSQL_URL: Optional[str] = None
    DB_SQLITE_URL: Optional[str] = None
    DB_MONGODB_URL: Optional[str] = None

    INIT_ADMIN_DATABASE: str = "postgres"
    INIT_ADMIN_USER: str = "postgres"
    INIT_ADMIN_PASSWORD: str = "root"

    SWAGGER_TITLE: str = "TotalChainEcommerceFastAPI"
    SWAGGER_DESCRIPTION: str = "API documentation for the TotalChainEcommerceFastAPI application"
    SWAGGER_CONTACT_NAME: str = "API Support"
    SWAGGER_CONTACT_EMAIL: str = "your.email@example.com"
    SWAGGER_SERVER_URL: str = "http://localhost:5000"
    SWAGGER_SERVER_DESCRIPTION: str = "Development server"

    EMAIL_FROM_EMAIL: str = "luism.desarrollo@gmail.com"
    EMAIL_FROM_NAME: str = "Delivery System"
    EMAIL_BREVO_API_KEY: str = ""
    EMAIL_ADMIN_EMAIL: str = "luism.desarrollo@gmail.com"

    STRIPE_SECRET_KEY: str = ""
    STRIPE_PUBLISHABLE_KEY: str = ""
    STRIPE_SUCCESS_URL: str = "http://localhost:4200/payment/success"
    STRIPE_CANCEL_URL: str = "http://localhost:4200/payment/cancel"

    OPENWA_BASE_URL: str = "http://localhost:2785"
    OPENWA_API_KEY: str = ""
    OPENWA_SESSION_ID: str = "totalchainecommerce-session"
    WHATSAPP_DEFAULT_COUNTRY_CODE: str = "34"

    ADMIN_DEFAULT_PASSWORD: str = "123456"
    UPLOAD_DIRECTORY: str = ""
    REFERENCE_REPO_ROOT: str = ""
    BASE_DIR: str = "."
    IMG_FALLBACK: str = "default_product.webp"
    DEFAULT_IMAGE_NAME: str = "default-product.webp"

    RATE_LIMIT_ENABLED: bool = False
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_SECONDS: int = 60

    EMAIL_WORKER_ENABLED: bool = True
    NOTIFICATION_WORKER_ENABLED: bool = True

    @property
    def jtw_expiration_minutes(self) -> int:
        return self.JWT_EXPIRATION_HOURS * 60

    @property
    def cors_origin_list(self) -> List[str]:
        if self.CORS_ORIGINS.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def provider(self) -> str:
        return _normalize_provider(self.DB_PROVIDER)

    @property
    def db_port(self) -> str:
        return self.DB_PORT or DEFAULT_PORTS.get(self.provider, "")

    def _build_sqlalchemy_url(self) -> str:
        provider = self.provider
        database = self.DB_DATABASE or "TotalChainEcommerceFA_DB"
        user = self.DB_USER
        password = self.DB_PASSWORD
        host = self.DB_HOST or "localhost"
        port = self.db_port

        if provider == "PostgreSQL":
            return self.DB_POSTGRESQL_URL or (
                f"postgresql+asyncpg://{user}:{password}@{host}:{port or '5432'}/{database}"
            )
        if provider == "MySQL":
            return self.DB_MYSQL_URL or (
                f"mysql+aiomysql://{user}:{password}@{host}:{port or '3306'}/{database}"
            )
        if provider == "SqlServer":
            if self.DB_SQLSERVER_URL:
                return self.DB_SQLSERVER_URL
            return (
                f"mssql+aioodbc://{user}:{password}@{host}:{port or '1433'}/{database}"
                f"?driver=ODBC+Driver+17+for+SQL+Server&TrustServerCertificate=yes"
            )
        if provider == "SQLite":
            return self.DB_SQLITE_URL or f"sqlite+aiosqlite:///./{database}.db"
        raise ValueError(f"Provider {provider} does not use a SQLAlchemy URL")

    @property
    def database_url(self) -> str:
        if self.provider == "MongoDB":
            return self.DB_MONGODB_URL or f"mongodb://localhost:27017/{self.DB_DATABASE}"
        return self._build_sqlalchemy_url()

    @property
    def mongodb_url(self) -> str:
        return self.database_url

    @property
    def mongodb_db_name(self) -> str:
        return self.DB_DATABASE or "TotalChainEcommerceFA_DB"

    @property
    def is_mongodb(self) -> bool:
        return self.provider == "MongoDB"

    @property
    def openwa_normalized_url(self) -> str:
        base = self.OPENWA_BASE_URL.rstrip("/")
        if not base.endswith("/api"):
            base = f"{base}/api"
        return base


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()