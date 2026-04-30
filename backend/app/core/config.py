from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    project_name: str = "Union Bank Fraud Intelligence Hub API"
    api_v1_str: str = "/api"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/union_fraud"
    frontend_origin: str = "http://localhost:5173"
    assistant_mode: str = "hybrid"
    llm_provider: str = "ollama"
    llm_enabled: bool = True
    llm_timeout_seconds: int = 120
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:14b"
    
    # Twilio settings
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_phone_number: str = ""
    twilio_whatsapp_number: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
