from pydantic import BaseModel, model_validator

from task.flow.steps import FlowStep, FlowStepUnion, StepType


class FlowSlot(BaseModel):
    name: str
    type: str
    label: str
    description: str

class Flow(BaseModel):
    id: str
    name: str = ""
    description: str | None = None
    slots: list[FlowSlot] = []
    steps: list[FlowStepUnion] = []

    def get_start_step(self) -> FlowStepUnion:
        for step in self.steps:
            if step.type == StepType.START:
                return step
        return self.steps[0]
    
    def get_step_by_id(self, step_id: str) -> FlowStepUnion | None:
        for step in self.steps:
            if step.id == step_id:
                return step
        return None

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

    def get_flow_by_id(self, flow_id: str) -> Flow | None:
        for flow in self.flows:
            if flow.id == flow_id:
                return flow
        return None


if __name__ == "__main__":
    data = {
        "slots": {
            "name": {"name": "name", "type": "text", "label": "Name", "description": "The name of the user"},
        },
        "flows": {
            "flow1": {"id": "flow1", "name": "Flow 1", "description": "Flow 1 description"},
        },
    }
    new_data = [v for v in data.items()]
    # print(new_data)



    data2 = {"a": "abc", "b": "def", "c": "ghi"}
    data3 = {"d": "jkl", "e": "mno", "f": "pqr"}
    new_data2 = list(zip(data2, data3))
    print(new_data2)
    new_data3 = {**data2, **data3}
    new_data4 = data2.update(data3)
    new_data5 = data2 | data3
    print(data2)
    print(new_data5)