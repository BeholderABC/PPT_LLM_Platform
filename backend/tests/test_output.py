from llm.factory import LLMFactory

from core.outline_generator import OutlineGenerator

from core.output_generator import OutputGenerator

from config import Config


def test_output():

    llm = LLMFactory.create()

    outline_generator = OutlineGenerator(
        llm
    )

    output_generator = OutputGenerator()

    outline = outline_generator.generate_outline(
        "人工智能发展趋势"
    )

    markdown = output_generator.generate_markdown(
        outline
    )

    print(
        markdown
    )


    output_generator.save_markdown(
        markdown,
        Config.DATA_DIR / "output.md"
    )


if __name__ == "__main__":
    test_output()