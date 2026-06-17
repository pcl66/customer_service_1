from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field

from domain.messages import BotMessage
from domain.state import DialogueState

class ActionResult(BaseModel):
    messages: list[BotMessage] = Field(default_factory=list)
    slot_updates: dict[str, Any] = Field(default_factory=dict)


class Action(ABC):
    name: str
    
    @abstractmethod
    async def run(self, state: DialogueState, kwargs: dict[str, Any]) -> ActionResult:
        pass