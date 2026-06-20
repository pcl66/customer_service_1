from domain.messages import BotMessage
from domain.state import DialogueState
from task.action.runner import ActionRunner
from task.commands.models import CommandUnion
from task.commands.processor import CommandProcessor
from task.flow.executor import FlowExecutor
from task.flow.loader import flow_list


class TaskHandler:
    def __init__(
        self,
        command_processor: CommandProcessor,
        action_runner: ActionRunner,
        flow_executor: FlowExecutor
    ):
        self.command_processor = CommandProcessor()
        self.action_runner = action_runner
        self.flow_executor = flow_executor
    async def execute(
        self,
        state: DialogueState,
        *,
        commands: list[CommandUnion]
    ) -> list[BotMessage]:
        # 1. 利用 CommandProcessor 执行 Commands 操作 state 的 active_task, system_active_task 等内容
        self.command_processor.run(command_list=commands, state=state, flow_list=flow_list)

        # TODO 2. FlowExecutor 执行 Flow
        messages = await self.flow_executor.execute(state, flow_list, self.action_runner)
        
        return messages