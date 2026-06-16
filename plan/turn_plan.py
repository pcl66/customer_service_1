from pydantic import BaseModel

from task.commands.models import Command

class TaskTurnPlan(BaseModel):
    commands: list[Command]

class KnowledgeTurnPlan(BaseModel):
    pass

class ChitchatTurnPlan(BaseModel):
    pass


class TurnPlan(BaseModel):
    task: TaskTurnPlan
    knowledge: KnowledgeTurnPlan | None
    chitchat: ChitchatTurnPlan | None