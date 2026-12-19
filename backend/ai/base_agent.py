from abc import ABC, abstractmethod


class BaseAgent[InputT, OutputT](ABC):
    name: str
    system_prompt: str
    model: str
    provider: str

    @abstractmethod
    async def run(self, content: InputT) -> OutputT:
        pass
