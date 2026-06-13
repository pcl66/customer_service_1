import yaml
from pathlib import Path

from task.flow.models import FlowList


class FlowLoader:
    def load(self, path: Path) -> FlowList:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return FlowList.model_validate(data)


if __name__ == "__main__":
    loader = FlowLoader()
    flow_list = loader.load(Path(__file__).parents[2] / "flow_config" / "user_flows.yml")
    print(flow_list)