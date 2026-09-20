import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def get_int_setting(name: str, default: int) -> int:
    value = os.getenv(name, str(default))

    try:
        return int(value)
    except ValueError:
        raise ValueError(
            f"{name} must be a valid integer. Received: {value}"
        )


class Settings:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

    GROQ_MODEL = os.getenv(
        "GROQ_MODEL",
        "llama-3.3-70b-versatile"
    )

    EMBEDDING_MODEL = os.getenv(
        "EMBEDDING_MODEL",
        "all-MiniLM-L6-v2"
    )

    CHUNK_SIZE = get_int_setting("CHUNK_SIZE", 800)
    CHUNK_OVERLAP = get_int_setting("CHUNK_OVERLAP", 150)

    if CHUNK_SIZE <= 0:
        raise ValueError("CHUNK_SIZE must be greater than zero.")

    if CHUNK_OVERLAP < 0 or CHUNK_OVERLAP >= CHUNK_SIZE:
        raise ValueError(
            "CHUNK_OVERLAP must be non-negative and smaller than CHUNK_SIZE."
        )

    MAX_UPLOAD_SIZE_MB = get_int_setting("MAX_UPLOAD_SIZE_MB", 20)

    if MAX_UPLOAD_SIZE_MB <= 0:
        raise ValueError("MAX_UPLOAD_SIZE_MB must be greater than zero.")

    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://127.0.0.1:5500,http://localhost:5500"
        ).split(",")
        if origin.strip()
    ]

    # Persistent storage root.
    # Defaults to the project root for local development.
    STORAGE_DIR = Path(
        os.getenv("STORAGE_DIR", str(BASE_DIR))
    ).expanduser()

    if not STORAGE_DIR.is_absolute():
        STORAGE_DIR = BASE_DIR / STORAGE_DIR

    UPLOAD_DIR = STORAGE_DIR / "uploads"

    CHROMA_DB_PATH = Path(
        os.getenv("CHROMA_DB_PATH", "chroma_db")
    ).expanduser()

    if not CHROMA_DB_PATH.is_absolute():
        CHROMA_DB_PATH = STORAGE_DIR / CHROMA_DB_PATH

    VECTOR_DB_DIR = CHROMA_DB_PATH


settings = Settings()

# Ensure storage directories exist.
settings.STORAGE_DIR.mkdir(parents=True, exist_ok=True)
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)