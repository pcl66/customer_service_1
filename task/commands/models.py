import json
from typing import Annotated, Any, Literal, Union
from pydantic import BaseModel, Field


class Command(BaseModel):
    command: str

class StartFlowCommand(Command):
    flow: str
    command: Literal["start_flow"]

class SetSlotsCommand(Command):
    slots: dict[str, Any]
    command: Literal["set_slots"]

class CancelFlowCommand(Command):
    command: Literal["cancel_flow"]

class ResumeFlowCommand(Command):
    flow: str
    command: Literal["resume_flow"]

CommandUnion = Annotated[
    Union[StartFlowCommand, SetSlotsCommand, CancelFlowCommand, ResumeFlowCommand],
    Field(discriminator="command")
]

COMMAND_NAME_TO_CLASS = {
    "start_flow": StartFlowCommand,
    "set_slots": SetSlotsCommand,
    "cancel_flow": CancelFlowCommand,
    "resume_flow": ResumeFlowCommand
}

if __name__ == "__main__":
    dict1 = {"command": "set_slots", "slots": {"order_number": "10001"}}
    dict1_json = json.dumps(dict1)
    setSlotsCommand = SetSlotsCommand.model_validate(dict1)
    setSlotsCommand2 = SetSlotsCommand.model_validate_json(dict1_json)

    print(setSlotsCommand)
    print(setSlotsCommand2)
    dict2 = setSlotsCommand.model_dump()
    dict2_json = setSlotsCommand2.model_dump_json()
    print(dict2, type(dict2))
    print(dict2_json, type(dict2_json))
