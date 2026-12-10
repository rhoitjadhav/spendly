from pydantic import BaseModel


class ModelQueryRequest(BaseModel):
    query: str


class ToolCall(BaseModel):
    name: str
    arguments: dict
    error: str | None = None


class ChatResponse(BaseModel):
    answer: str
    tool_calls: list[ToolCall] = []
