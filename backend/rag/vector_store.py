import faiss
import numpy as np


class VectorStore:

    def __init__(self):

        self.index = None

        self.documents = []


    def build(
            self,
            embeddings,
            documents
    ):

        embeddings = np.array(
            embeddings
        ).astype("float32")

        dim = embeddings.shape[1]

        self.index = faiss.IndexFlatL2(
            dim
        )

        self.index.add(
            embeddings
        )

        self.documents = documents


    def search(
            self,
            query_embedding,
            top_k=3
    ):

        query_embedding = np.array(
            query_embedding
        ).astype("float32")

        distances, indices = self.index.search(

            query_embedding,

            top_k
        )

        results = []

        for idx in indices[0]:

            results.append(

                self.documents[idx]
            )

        return results