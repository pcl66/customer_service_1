import asyncio
from domain.context import TaskContext
from domain.messages import BotMessage
from domain.state import DialogueState
from task.action.base import ActionResult
from task.action.builder import build_action_runner
from task.action.registry import ActionRegistry
from task.action.runner import ActionCall, ActionRunner
from task.flow.executor import FlowExecutor
from task.flow.loader import flow_list


# class FakeActionRunner(ActionRunner):
#     def __init__(self):
#         self.calls = []

#     async def run(self, action_call: ActionCall, state: DialogueState) -> ActionResult:
#         self.calls.append(action_call)
#         return ActionResult(messages=[BotMessage(text=f"<{action_call.action_name}>")])


async def main():
    executor = FlowExecutor()
    state = DialogueState(
        sender_id="u1",
        active_task=TaskContext(flow_id="onboarding", step_id="start"),
    )
    runner = build_action_runner(ActionRegistry())

    messages = await executor.execute(state, flow_list, runner)

    print(messages)


if __name__ == "__main__":
    asyncio.run(main())
