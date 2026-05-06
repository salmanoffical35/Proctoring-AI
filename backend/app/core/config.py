from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "AI Proctoring API"
    secret_key: str = "change_me_in_production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 8
    database_url: str = "sqlite:///./proctoring.db"
    cors_origins: str = "*"


settings = Settings()
