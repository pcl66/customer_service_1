import asyncio
import logging
from keyword import kwlist
from domain.context import CollectedSystemContext, TaskContext
from domain.messages import BotMessage
from domain.state import DialogueState
from task.action.base import ActionResult
from task.action.builder import build_action_runner
from task.action.registry import ActionRegistry
from task.action.runner import ActionCall, ActionRunner
from task.flow.links import ConditionalLink, FallbackLink, StaticLink
from task.flow.loader import flow_list
from task.flow.models import FlowList
from task.flow.steps import ActionStep, CollectSlotStep, EndFlowStep, FlowStepUnion, StartFlowStep

logger = logging.getLogger(__name__)


class FlowExecutor:
    async def execute(
        self,
        state: DialogueState,
        flow_list: FlowList,
        action_runner: ActionRunner
    ) -> list[BotMessage]:
        final_messages: list[BotMessage] = []
        logger.info("开始执行steps, 推进流程")
        while True:
            action_call: ActionCall = self._advance_step(state, flow_list)
            logger.info("推进流程后, 得到的 action_call: %s", action_call.model_dump())
            
            if action_call.action_name == "action_listen":
                logger.info("推进流程后, 得到的 action_call 为 action_listen, 结束流程")
                break
            else:
                logger.info("开始执行 action")
                action_result: ActionResult = await action_runner.run(action_call, state)
                state.set_slots(action_result.slot_updates)
                logger.info("执行 action 后, 得到的 slot_updates: %s", action_result.slot_updates)
                final_messages.extend(action_result.messages)
                logger.info("执行 action 后, 得到的 messages: %s", action_result.messages)
        logger.info("执行流程结束, 得到的 messages: %s", final_messages)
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
                elif isinstance(step, CollectSlotStep):
                    self._run_collect_slot_step(step, state)
                elif isinstance(step, ActionStep):
                    action_call = self._run_action_step(step, state)
                elif isinstance(step, EndFlowStep):
                    action_call = self._run_end_step(state)
                if action_call is not None:
                    return action_call

    def _run_start_step(self, step: StartFlowStep, state: DialogueState) -> None:
        # 更新active_task.step_id 移动到下一个步骤
        self._move_to_next_step(state, step)
        return None

    def _run_action_step(self, step: ActionStep, state: DialogueState):
        # 更新active_task.step_id 移动到下一个步骤
        self._move_to_next_step(state, step)
        if isinstance(step.args, str):
            # TODO 兼容 str 类型的 args
            attr_name = step.args.split(".")[1]
            attr_value = getattr(state.active_system_task, attr_name)
            action_kwargs = attr_value
        else:
            action_kwargs = step.args
        return ActionCall(action_name=step.action, action_kwargs=action_kwargs) 

    def _run_collect_slot_step(
        self,
        step: CollectSlotStep,
        state: DialogueState
    ):
        # todo 简化版
        # 1. 根据 focused_obj 自动填槽
        self._fill_slots_from_focused_object(step, state)
        # 2. 如果槽位已填，则直接推进
        if state.get_current_task().slots.get(step.slot_name) is not None:
            # 3. 更新 step_id 移动到下一个步骤
            self._move_to_next_step(state, step)
            return None
        else:
            # 4. 激活 系统收集 flow
            system_collect_flow = flow_list.get_flow_by_id("system_collect_information")
            if system_collect_flow is None:
                raise ValueError("system collect flow not found")
            state.add_system_task(
                CollectedSystemContext(
                    flow_id="system_collect_information",
                    step_id=system_collect_flow.get_start_step().id,
                    slot_name=step.slot_name,
                    response={"text": step.response.text or ""}
                )
            )
            return None

    def _run_end_step(self, state: DialogueState) -> None:
        if state.active_system_task:
            state.active_system_task = None
        else:
            state.active_task = None
        return None
    
    def _fill_slots_from_focused_object(self, step: CollectSlotStep, state: DialogueState):
        """根据 focused_object 填充 订单号或商品 ID 槽位
        """
        if state.focused_object is None:
            return
        if step.slot_name == "order_number" and state.focused_object.type == "order":
            state.set_slots({"order_number": state.focused_object.id})
        elif step.slot_name == "product_id" and state.focused_object.type == "product":
            state.set_slots({"product_id": state.focused_object.id})

    def _move_to_next_step(
        self,
        state: DialogueState,
        step: FlowStepUnion,
    ):
        # next_step_id = step.next[0].target
        # state.get_current_task().step_id = next_step_id
        next_step_id = self._resolve_next_step_id(state, step)
        if next_step_id:
            state.get_current_task().step_id = next_step_id
        return None
    
    def _resolve_next_step_id(
        self,
        state: DialogueState,
        step: FlowStepUnion,
    ) -> str | None:
        fallback_target: str | None = ""
        for link in step.next:
            if isinstance(link, ConditionalLink):
                if self._eval_condition(link.condition, state):
                    return link.target
            elif isinstance(link, StaticLink):
                return link.target
            elif isinstance(link, FallbackLink):
                fallback_target = link.target
        if fallback_target:
            return fallback_target
    
    def _eval_condition(
        self,
        condition: str,
        state: DialogueState
    ) -> bool:
        slots_dict = state.active_task.slots if state.active_task else {}
        context_dict = state.active_system_task.model_dump() if state.active_system_task else {}
        res = eval(
            condition,
            {},
            {
                "slots": slots_dict,
                "context": context_dict
            }
        )
        return res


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