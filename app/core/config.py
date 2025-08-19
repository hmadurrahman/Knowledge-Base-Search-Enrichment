from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    # --- core ---
    ENV: str = Field(default="local")
    DATA_DIR: str = Field(default=str(ROOT / "data"))
    UPLOAD_DIR: str = Field(default=str(ROOT / "uploads"))
    DATABASE_URL: str = Field(default=f"sqlite:///{ROOT / 'data' / 'app.db'}")

    # chunking/embeddings
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    BATCH_SIZE: int = 64

    # OpenAI
    OPENAI_API_KEY: str | None = None
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_MODEL: str = "text-embedding-3-small"  # some modules reference this

    # >>> ADD THESE <<<
    LLM_MODEL: str = "gpt-4o-mini"
    MAX_CONTEXT_CHARS: int = 12000  # trim retrieved context if needed

    class Config:
        env_file = ROOT / ".env"
        extra = "ignore"

settings = Settings()
Path(settings.DATA_DIR).mkdir(parents=True, exist_ok=True)
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
