from schemas.outline import Outline
from schemas.outline import Section
from schemas.outline import Slide


def test_outline():
    outline = Outline(
        title="人工智能",
        sections=[
            Section(
                title="基础",
                slides=[
                    Slide(
                        title="什么是AI"
                    ),
                    Slide(
                        title="发展历史"
                    )
                ]
            )
        ]
    )

    print(outline.model_dump_json(indent=2))


if __name__ == "__main__":
    test_outline()