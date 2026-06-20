import asyncio
from keyword import kwlist
from domain.context import TaskContext
from domain.messages import BotMessage
from domain.state import DialogueState
from task.action.base import ActionResult
from task.action.builder import build_action_runner
from task.action.registry import ActionRegistry
from task.action.runner import ActionCall, ActionRunner
from task.flow.loader import flow_list
from task.flow.models import FlowList
from task.flow.steps import ActionStep, CollectSlotStep, EndFlowStep, FlowStepUnion, StartFlowStep


class FlowExecutor:
    async def execute(
        self,
        state: DialogueState,
        flow_list: FlowList,
        action_runner: ActionRunner
    ) -> list[BotMessage]:
        final_messages: list[BotMessage] = []
        while True:
            action_call: ActionCall = self._advance_step(state, flow_list)

            if action_call.action_name == "action_listen":
                break
            else:
                action_result: ActionResult = await action_runner.run(action_call, state)
                state.set_slots(action_result.slot_updates)
                final_messages.extend(action_result.messages)

        return final_messages

    def _advance_step(self, state: DialogueState, flow_list: FlowList) -> ActionCall:
        while True:
            current_task = state.get_current_task()
            if current_task is None:
                return ActionCall(action_name="action_listen")
            else:
                current_flow = flow_list.get_flow_by_id(current_task.flow_id)
                if not current_flow:
                    return ActionCall(action_name="action_listen")
                step: FlowStepUnion | None = current_flow.get_step_by_id(current_task.step_id)
                action_call: ActionCall | None = None
                if isinstance(step, StartFlowStep):
                    action_call = self._run_start_step(step, state)
                # TODO
                # elif isinstance(step, CollectSlotStep):
                #     self._run_collect_slot_step()
                elif isinstance(step, ActionStep):
                    action_call = self._run_action_step(step, state)
                elif isinstance(step, EndFlowStep):
                    action_call = self._run_end_step(state)
                if action_call is not None:
                    return action_call

    def _run_start_step(self, step: StartFlowStep, state: DialogueState) -> None:
        # 更新active_task.step_id
        next_step_id = step.next[0].target
        state.active_task.step_id = next_step_id
        return None

    def _run_action_step(self, step: ActionStep, state: DialogueState):
        next_step_id = step.next[0].target
        state.active_task.step_id = next_step_id
        if isinstance(step.args, str):
            # TODO
            action_kwargs = {"text": "test"}
        else:
            action_kwargs = step.args
        return ActionCall(action_name=step.action, action_kwargs=action_kwargs) 

    def _run_end_step(self, state: DialogueState) -> None:
        if state.active_system_task:
            state.active_system_task = None
        else:
            state.active_task = None
        return None


if __name__ == "__main__":
    from domain.context import StartedSystemContext
    from task.action.base import ActionResult

    class MockActionRunner:
        async def run(self, action_call: ActionCall, state: DialogueState) -> ActionResult:
            print(f"  [mock] action={action_call.action_name} kwargs={action_call.action_kwargs}")
            return ActionResult(messages=[BotMessage(text=f"<{action_call.action_name} response>")])

    async def test():
        flow_executor = FlowExecutor()
        state = DialogueState(
            sender_id="test_user",
            active_system_task=StartedSystemContext(
                step_id="start",
                started_flow_id="order_query",
                started_flow_name="订单查询",
            ),
        )

        result = await flow_executor.execute(state, flow_list, MockActionRunner())
        print("=== result messages ===")
        for msg in result:
            print(msg.text)

    asyncio.run(test())