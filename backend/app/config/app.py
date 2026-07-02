from pydantic_settings import BaseSettings

class AppSettings(BaseSettings):
    env: str = "development"
    log_level: str = "INFO"

app_settings = AppSettings()
