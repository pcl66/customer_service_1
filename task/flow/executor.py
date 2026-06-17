from domain.messages import BotMessage
from domain.state import DialogueState
from task.action.runner import ActionRunner
from task.flow.models import FlowList


class FlowExecutor:
    async def executor(
        self,
        state: DialogueState,
        flow_list: FlowList,
        action_runner: ActionRunner
    ) -> list[BotMessage]:
        return [BotMessage(text="final executor content")]