from enum import Enum
from typing import Annotated, Literal
from pydantic import BaseModel, Field, field_validator

from task.flow.links import FlowStepLinkUnion, StaticLink, ConditionalLink, FallbackLink


class ResponseDefinition(BaseModel):
    model: str = ''
    text: str | None = None
    prompt: str | None = None

class SlotValidation(BaseModel):
    condition: str | None = None
    failure_response: ResponseDefinition | None = None

class StepType(str, Enum):
    START = 'start'
    COLLECT = 'collect'
    ACTION = 'action'
    END = 'end'

class FlowStep(BaseModel):
    id: str
    type: StepType
    next: list[FlowStepLinkUnion] = []
    description: str = ''

    @field_validator('next', mode='before')
    @classmethod
    def normalize_next(cls, v) -> list[FlowStepLinkUnion]:
        if not v:
            return []
        if isinstance(v, str):
            return [StaticLink(target=v)]
        result = []
        for item in v:
            if isinstance(item, str):
                result.append(StaticLink(target=item))
            elif isinstance(item, dict):
                if 'if' in item:
                    result.append(ConditionalLink(condition=item['if'], target=item['then']))
                elif 'else' in item:
                    result.append(FallbackLink(target=item['else']))
        return result

class StartFlowStep(FlowStep):
    type: Literal[StepType.START]

class CollectSlotStep(FlowStep):
    type: Literal[StepType.COLLECT]
    slot_name: str
    response: ResponseDefinition
    validation: SlotValidation | None = None

class ActionStep(FlowStep):
    type: Literal[StepType.ACTION]
    action: str
    args: dict | str = {}

class EndFlowStep(FlowStep):
    type: Literal[StepType.END]

FlowStepUnion = Annotated[
    StartFlowStep | CollectSlotStep | ActionStep | EndFlowStep,
    Field(discriminator='type')
]
