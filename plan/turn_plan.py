from pydantic import BaseModel, Field

from task.commands.models import Command

class TaskTurnPlan(BaseModel):
    commands: list[Command]

class KnowledgeTurnPlan(BaseModel):
    intents: list[str] = Field(default_factory=list)

class ChitchatTurnPlan(BaseModel):
    pass


class TurnPlan(BaseModel):
    task: TaskTurnPlan | None
    knowledge: KnowledgeTurnPlan | None
    chitchat: ChitchatTurnPlan | None