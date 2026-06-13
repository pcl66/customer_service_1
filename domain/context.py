from pydantic import BaseModel, Field


class TaskContext(BaseModel):
    flow_id: str
    step_id: str
    slots: dict = Field(default_factory=dict)


class SystemContext(BaseModel):
    flow_id: str
    step_id: str
