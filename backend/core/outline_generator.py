import json
from schemas.outline import Outline
from llm.prompt_manager import PromptManager

class OutlineGenerator:
    def __init__(self, llm):
        self.llm = llm

    def generate_outline(self, input_text: str) -> Outline:
        system_prompt, user_prompt = PromptManager.build_outline_prompt(
            input_text
        )
        response = self.llm.generate(
            system_prompt, user_prompt
        )
        data = self._parse_json(
            response
        )
        if not response.strip():
            print(
                "LLM返回为空，使用Fallback Outline"
            )

            return Outline.model_validate(

                {
                    "title": input_text,

                    "sections": [

                        {
                            "title": "引言",

                            "slides": [

                                {
                                    "title": "研究背景",

                                    "content": []
                                },

                                {
                                    "title": "研究意义",

                                    "content": []
                                }
                            ]
                        }
                    ]
                }
            )
        return Outline.model_validate(
            data
        )

    @staticmethod
    def _parse_json(text: str):
        text = text.strip()

        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "")

        if not text:
            raise ValueError("LLM返回空内容，请检查模型调用或Prompt")

        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            print("LLM原始输出:\n", text)
            raise ValueError(f"JSON解析失败: {e}") from e