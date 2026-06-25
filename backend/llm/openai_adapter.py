from openai import OpenAI

from config import Config


class OpenAIAdapter:

    def __init__(self):

        self.client = OpenAI(

            api_key=Config.LLM_API_KEY,

            base_url=Config.LLM_BASE_URL,

            timeout=120.0
        )

        self.model = Config.DEFAULT_MODEL


    def generate(
            self,
            system_prompt: str,
            user_prompt: str
    ) -> str:

        try:
            print(f"开始LLM调用: {user_prompt}")
            response = self.client.chat.completions.create(

                model=self.model,

                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ],

                temperature=1
            )
            print(f"LLM调用完毕")

            return response.choices[0].message.content

        except Exception as e:

            print(
                f"LLM调用失败: {e}"
            )

            return ""