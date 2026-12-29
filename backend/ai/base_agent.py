from abc import ABC, abstractmethod
from typing import Any


class BaseAgent(ABC):
    name: str
    system_prompt: str
    model: str
    provider: str

    @abstractmethod
    async def run(self, content: Any) -> Any:
        pass
