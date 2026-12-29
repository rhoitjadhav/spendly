import os

from ai.core.constants import ModelProvider
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from pydantic import BaseModel


class LLM:
    def __init__(self, model: str, provider: ModelProvider, temperature: float = 1, **kwargs):
        if provider == ModelProvider.OPENROUTER:
            from langchain_openai import ChatOpenAI
            self._llm_client = ChatOpenAI(
                model=model,
                temperature=temperature,
                base_url="https://openrouter.ai/api/v1",
                api_key=os.environ["OPENROUTER_API_KEY"],
                **kwargs,
            )
        else:
            self._llm_client = init_chat_model(
                model, model_provider=provider, temperature=temperature, **kwargs
            )

    def get_llm_client(self) -> BaseChatModel:
        return self._llm_client

    def with_structured_output(self, pydantic_model: type[BaseModel]):
        return self._llm_client.with_structured_output(pydantic_model)

    def bind_tools(self, tools: list):
        return self._llm_client.bind_tools(tools)
