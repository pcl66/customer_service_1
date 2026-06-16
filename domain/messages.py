from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class MessageObject(BaseModel):
    type: str
    id: str
    title: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class MessageType(str, Enum):
    TEXT = "text"
    OBJECT = "object"


class UserMessage(BaseModel):
    sender_id: str
    type: MessageType
    text: str | None = None
    object: MessageObject | None = None
    message_id: str | None = None


class BotMessage(BaseModel):
    text: str | None = None
    object: MessageObject | None = None


class ProcessResult(BaseModel):
    sender_id: str
    message_id: str
    messages: list[BotMessage]
