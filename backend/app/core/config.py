from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    """Define the application's configurable settings.

    Values are loaded from the environment and provide development defaults.
    """

    APP_NAME: str = "ErrorLog Management"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    API_PREFIX: str = ""
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"
    UPLOAD_DIR: str = "uploads"
    DATABASE_NAME: str
    DATABASE_USER: str
    DATABASE_PASSWORD: SecretStr
    DATABASE_HOST: str
    DATABASE_PORT: int
    DATABASE_DRIVER: str = "postgresql+asyncpg"
    TEST_DATABASE_NAME: str | None = None
    TEST_DATABASE_USER: str | None = None
    TEST_DATABASE_PASSWORD: SecretStr | None = None
    TEST_DATABASE_HOST: str | None = None
    TEST_DATABASE_PORT: int | None = None
    TEST_DATABASE_DRIVER: str | None = None
    JWT_SECRET_KEY: SecretStr = Field(
        min_length=32, description="Secret key for JWT token generation"
    )
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ADMIN_USERNAME: str | None = None
    ADMIN_EMAIL: str | None = None
    ADMIN_PASSWORD: SecretStr | None = None
    MAILJET_API_KEY: str | None = None
    MAILJET_API_SECRET: SecretStr | None = None
    MAIL_FROM: str | None = None
    MAILJET_FROM: str | None = None
    MAIL_FROM_NAME: str = "ErrorLog Management"

    @property
    def cors_origins(self) -> list[str]:
        return [
            origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()
        ]

    @property
    def database_url(self) -> str:
        """Build the database connection URL from the configured settings.

        The URL is used by the database engine during startup.
        """
        return URL.create(
            drivername=self.DATABASE_DRIVER,
            username=self.DATABASE_USER,
            password=self.DATABASE_PASSWORD.get_secret_value(),
            host=self.DATABASE_HOST,
            port=self.DATABASE_PORT,
            database=self.DATABASE_NAME,
        ).render_as_string(hide_password=False)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
