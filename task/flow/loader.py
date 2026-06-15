import yaml
from pathlib import Path

from task.flow.models import FlowList


class FlowLoader:
    def load(self, path: Path) -> FlowList:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return FlowList.model_validate(data)

loader = FlowLoader()
user_flows = loader.load(Path(__file__).parents[2] / "flow_config" / "user_flows.yml")
system_flows = loader.load(Path(__file__).parents[2] / "flow_config" / "system_flows.yml")
# slots 的 key 重复则报错
if user_flows.slots.keys() & system_flows.slots.keys():
    raise ValueError("slot keys duplicate")

flow_list = FlowList.model_construct(flows=user_flows.flows + system_flows.flows, slots=user_flows.slots | system_flows.slots)

# if __name__ == "__main__":
#     loader = FlowLoader()
#     flow_list = loader.load(Path(__file__).parents[2] / "flow_config" / "user_flows.yml")
#     print(flow_list)