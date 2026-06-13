from pydantic import BaseModel, model_validator

from task.flow.steps import FlowStep, FlowStepUnion


class FlowSlot(BaseModel):
    name: str
    type: str
    label: str
    description: str

class Flow(BaseModel):
    id: str
    name: str | None = None
    description: str | None = None
    slots: list[FlowSlot] = []
    steps: list[FlowStepUnion]

class FlowList(BaseModel):
    flows: list[Flow] = []
    slots: dict[str, FlowSlot] = {}

    @model_validator(mode='before')
    @classmethod
    def normalize(cls, data: dict) -> dict:
        slots_raw = data.get('slots', {})
        data['slots'] = {k: {'name': k, **v} for k, v in slots_raw.items()}
        flows_raw = data.get('flows', {})
        data['flows'] = [{'id': k, **v} for k, v in flows_raw.items()]
        return data
