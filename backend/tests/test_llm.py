from llm.factory import LLMFactory

def test_llm():

    llm = LLMFactory.create()
    result = llm.generate(
        "你是谁？"
    )
    print(result)


if __name__ == "__main__":
    test_llm()