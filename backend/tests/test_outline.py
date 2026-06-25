from llm.factory import LLMFactory
from core.outline_generator import OutlineGenerator

def test_outline():
    llm = LLMFactory.create()
    generator = OutlineGenerator(
        llm
    )
    outline = generator.generate_outline(
        "人工智能发展趋势"
    )
    print(
        outline.model_dump_json(
            indent=2
        )
    )

if __name__ == "__main__":
    test_outline()