from pydantic import BaseModel, Field

from task.commands.models import CommandUnion

class TaskTurnPlan(BaseModel):
    commands: list[CommandUnion]

class KnowledgeTurnPlan(BaseModel):
    intents: list[str] = Field(default_factory=list)

class ChitchatTurnPlan(BaseModel):
    pass


class TurnPlan(BaseModel):
    task: TaskTurnPlan | None
    knowledge: KnowledgeTurnPlan | None
    chitchat: ChitchatTurnPlan | None


if __name__ == "__main__":
    turn_plan_dict = {
        "task": {
            "commands": [
                {
                    "command": "start_flow",
                    "flow": "flow_id"
                }
            ]
        },
        "knowledge": None,
        "chitchat": None
    }
    turn_plan = TurnPlan.model_validate(turn_plan_dict)
    print(turn_plan)
    