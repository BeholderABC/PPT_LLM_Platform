class RetrievalQueryBuilder:

    def build(
            self,
            topic: str,
            section_title: str,
            slide_title: str
    ) -> str:

        return f"""
主题：
{topic}

章节：
{section_title}

页面：
{slide_title}
"""