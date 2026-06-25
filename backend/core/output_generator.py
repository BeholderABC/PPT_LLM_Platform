from schemas.outline import Outline
from pathlib import Path

class OutputGenerator:

    def generate_markdown(
            self,
            outline: Outline
    ) -> str:

        lines = []

        # 总标题
        lines.append(
            f"# {outline.title}"
        )

        lines.append("")

        for section in outline.sections:

            # 一级章节
            lines.append(
                f"## {section.title}"
            )

            lines.append("")

            for i, slide in enumerate(
                    section.slides,
                    start=1
            ):

                lines.append(
                    f"### Slide {i}：{slide.title}"
                )

                for point in slide.content:

                    lines.append(
                        f"- {point}"
                    )

                lines.append("")

        return "\n".join(
            lines
        )

    def save_markdown(
            self,
            markdown: str,
            file_path: str
    ):

        file_path = Path(
            file_path
        )

        file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
                file_path,
                "w",
                encoding="utf-8"
        ) as f:
            f.write(
                markdown
            )