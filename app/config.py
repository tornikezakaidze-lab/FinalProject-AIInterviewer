from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    gcp_project: str
    gcp_location: str = "europe-west4"
    model_name: str = "gemini-2.5-flash-lite"
    min_questions: int = 5
    max_questions: int = 12


settings = Settings()