from schemas.outline import Outline

from rag.query_builder import RetrievalQueryBuilder

import json
import re


class RAGNodeProcessor:

    def __init__(
            self,
            llm,
            embedder,
            vector_store
    ):

        self.llm = llm

        self.embedder = embedder

        self.vector_store = vector_store

        self.query_builder = RetrievalQueryBuilder()


    def process_outline(
            self,
            outline: Outline,
            top_k: int = 3
    ) -> Outline:

        for section in outline.sections:

            # -------------------------
            # 1. 收集 section 所有检索结果
            # -------------------------

            retrieval_results = []

            for slide in section.slides:

                query = self.query_builder.build(

                    outline.title,

                    section.title,

                    slide.title
                )

                query_vector = self.embedder.embed(
                    [query]
                )

                docs = self.vector_store.search(

                    query_vector,

                    top_k=top_k
                )

                retrieval_results.append(

                    {
                        "slide_title": slide.title,

                        "docs": docs
                    }
                )

            # -------------------------
            # 2. 一次性生成整个 section
            # -------------------------

            generated = self.generate_section_content(

                section.title,

                retrieval_results
            )

            # -------------------------
            # 3. 写回 slides
            # -------------------------

            for slide in section.slides:

                slide.content = generated.get(

                    slide.title,

                    []
                )

        return outline


    def generate_section_content(
            self,
            section_title: str,
            retrieval_results: list
    ) -> dict:

        context = ""

        for item in retrieval_results:

            context += f"""

页面标题：
{item["slide_title"]}

检索内容：
{chr(10).join(item["docs"])}

"""

        prompt = f"""
你是一位专业PPT设计师。

请根据章节内容，
为每个页面生成3-5条PPT要点。

要求：

1. 每条不超过20字
2. 内容精炼
3. 适合PPT展示
4. 不要解释
5. 返回JSON

JSON格式：

{{
    "页面标题":[
        "要点1",
        "要点2"
    ]
}}

章节：

{section_title}

内容：

{context}
"""

        print("开始Section级LLM生成")
        print(prompt[:3000])

        response = self.llm.generate(
            prompt
        )

        print("Section级LLM生成完成")



        import json

        try:

            return self.extract_json(
                response
            )

        except Exception as e:

            print(
                f"JSON解析失败: {e}"
            )

            print(response)

            # fallback
            result = {}

            for item in retrieval_results:

                result[
                    item["slide_title"]
                ] = [

                    "内容生成失败"
                ]

            return result

    def extract_json(
                self,
                text: str
    ):

        text = text.strip()

        # ---------------------------------
        # 1. 去掉 markdown code block
        # ---------------------------------

        text = re.sub(
            r"^```json",
            "",
            text,
            flags=re.MULTILINE
        )

        text = re.sub(
            r"^```",
            "",
            text,
            flags=re.MULTILINE
        )

        text = text.strip()

        # ---------------------------------
        # 2. 提取第一个 {}
        # ---------------------------------

        match = re.search(

            r"\{.*\}",

            text,

            re.DOTALL
        )

        if not match:
            raise ValueError(
                "未找到JSON内容"
            )

        json_text = match.group()

        # ---------------------------------
        # 3. JSON解析
        # ---------------------------------

        return json.loads(
            json_text
        )