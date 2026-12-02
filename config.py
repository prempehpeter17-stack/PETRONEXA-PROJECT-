from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    APP_NAME: str = "PetroNexa"
    APP_ENV: str = "development"
    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: str = "development-only-change-this"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    DATABASE_URL: str = "postgresql+psycopg://petronexa:petronexa_dev_password@localhost:5432/petronexa"
    CORS_ORIGINS: str = "http://localhost:5173"
    @property
    def cors_origins(self):
        return [x.strip() for x in self.CORS_ORIGINS.split(",") if x.strip()]
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()
