from llm.openai_adapter import OpenAIAdapter

class LLMFactory:
    @staticmethod
    def create(provider="openai"):
        if provider == "openai":
            return OpenAIAdapter()
        raise ValueError(
            f"未知模型提供方: {provider}"
        )