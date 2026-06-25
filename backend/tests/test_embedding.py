import os

os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from rag.embedder import Embedder


def test_embedding():

    print("第一次")

    e1 = Embedder()

    print("第二次")

    e2 = Embedder()

    print(
        e1 is e2
    )

    vectors = e1.embed(

        [
            "人工智能",

            "机器学习"
        ]
    )

    print(
        vectors.shape
    )


if __name__ == "__main__":
    test_embedding()