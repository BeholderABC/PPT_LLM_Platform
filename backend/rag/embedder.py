import os

os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
from openai import OpenAI
from config import Config
from sentence_transformers import SentenceTransformer


class Embedder:

    _instance = None

    def __new__(cls):

        if cls._instance is None:

            cls._instance = super().__new__(
                cls
            )

        return cls._instance

    def __init__(self):

        if hasattr(
            self,
            "_initialized"
        ):
            return

        print("开始加载Embedding模型...")
        self.model = SentenceTransformer(
              str(
                Config.EMBEDDING_MODEL_PATH
            )
        )
        print("Embedding模型加载完成")

        self._initialized = True


    def embed(
            self,
            texts: list[str]
    ):

        return self.model.encode(
            texts
        )

if __name__ == "__main__":
    embedder = Embedder()
