import os

os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from rag.embedder import Embedder

from rag.vector_store import VectorStore


def test_search():

    docs = [

        "机器学习是人工智能的重要分支。",

        "深度学习基于多层神经网络。",

        "Transformer是现代大模型的核心架构。",

        "卷积神经网络适合图像处理。"
    ]

    embedder = Embedder()

    vectors = embedder.embed(
        docs
    )

    store = VectorStore()

    store.build(
        vectors,
        docs
    )

    query = embedder.embed(

        [
            "什么是Transformer？"
        ]
    )

    result = store.search(
        query
    )

    print(
        result
    )


if __name__ == "__main__":
    test_search()