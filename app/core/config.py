from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    OPENAI_API_KEY: str = ""
    LAW_API_ID: str = ""  # Optional, defaults to empty string for Mock Mode
    LAW_API_BASE_URL: str = "http://www.law.go.kr/DRF"

    class Config:
        env_file = ".env"

settings = Settings()
