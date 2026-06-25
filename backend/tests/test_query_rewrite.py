from llm.factory import LLMFactory

from rag.query_rewriter import QueryRewriter


def test_rewrite():

    llm = LLMFactory.create()

    rewriter = QueryRewriter(
        llm
    )

    result = rewriter.rewrite(

        "全球人工智能发展格局"
    )

    print(
        result
    )


if __name__ == "__main__":
    test_rewrite()