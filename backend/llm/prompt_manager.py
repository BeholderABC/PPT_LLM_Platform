class PromptManager:

    @staticmethod
    def build_outline_prompt(input_text: str):

        return f"""
你是一位专业的PPT设计专家。

请根据用户提供的主题，生成一个结构化的PPT大纲。

要求：

1. 内容逻辑清晰；
2. 适合学术汇报；
3. 章节层次明确；
4. 每个章节包含若干页；
5. 每页必须包含3-6条具体的内容要点，要点的内容要充实、有细节。

必须严格输出JSON，不允许输出解释文字。

JSON格式如下：

{{
    "title":"主题",

    "sections":[
        {{
            "title":"章节标题",

            "slides":[
                {{
                    "title":"页面标题",
                    "content":["具体的要点1","具体的要点2","具体的要点3"]
                }}
            ]
        }}
    ]
}}
""", f"""
用户输入：

{input_text}
"""