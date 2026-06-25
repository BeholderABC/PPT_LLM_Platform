import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

class Config:
    LLM_API_KEY = os.getenv("LLM_API_KEY")
    LLM_BASE_URL = os.getenv("LLM_BASE_URL")
    DEFAULT_MODEL = os.getenv("DEFAULT_MODEL")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL")
    BASE_DIR = Path(
        __file__
    ).resolve().parent
    MODEL_DIR = BASE_DIR / "models"
    EMBEDDING_MODEL_PATH = (
            MODEL_DIR / "bge-small-zh-v1.5"
    )
    DATA_DIR = BASE_DIR / "data"

    MAX_INPUT_LENGTH = 12000
    REQUEST_TIMEOUT = 30
    MAX_RETRY = 3

    # Image Generation
    IMAGE_GEN_API_KEY = os.getenv("IMAGE_GEN_API_KEY", "")
    IMAGE_GEN_BASE_URL = os.getenv("IMAGE_GEN_BASE_URL", "")
    IMAGE_GEN_PROVIDER = os.getenv("IMAGE_GEN_PROVIDER", "nanobanana")
    IMAGE_GEN_MODEL = os.getenv("IMAGE_GEN_MODEL", "")
    IMAGE_GEN_TIMEOUT = int(os.getenv("IMAGE_GEN_TIMEOUT", "120"))

    # PPT Generation
    PPT_OUTPUT_DIR = BASE_DIR / "output" / "pptx"
    DEFAULT_THEME = os.getenv("DEFAULT_PPT_THEME", "business")
