from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    db_host: str = os.getenv("DB_HOST", "localhost")
    db_port: int = int(os.getenv("DB_PORT", "3306"))
    db_name: str = os.getenv("DB_NAME", "erpx_reporting")
    db_user: str = os.getenv("DB_USER", "readonly_user")
    db_password: str = os.getenv("DB_PASSWORD", "change_me")
    llm_provider: str = os.getenv("LLM_PROVIDER", "none")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    sql_max_rows: int = int(os.getenv("SQL_MAX_ROWS", "500"))
    sql_timeout_seconds: int = int(os.getenv("SQL_TIMEOUT_SECONDS", "20"))
    sql_allow_write: bool = os.getenv("SQL_ALLOW_WRITE", "false").lower() == "true"
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

settings = Settings()