import logging

from domain.context import CanceledSystemContext, InterruptedSystemContext, ResumedSystemContext, StartedSystemContext, TaskContext
from domain.state import DialogueState
from task.commands.models import CancelFlowCommand, Command, CommandUnion, ResumeFlowCommand, SetSlotsCommand, StartFlowCommand
from task.flow.loader import flow_list
from task.flow.models import FlowList
from task.flow.steps import StepType

logger = logging.getLogger(__name__)


class CommandProcessor:
    def run(
        self,
        command_list: list[CommandUnion],
        state: DialogueState,
        flow_list: FlowList
    ):
        for command in command_list:
            self._apply(command, state, flow_list)
        
        logger.info("本次执行的活跃任务和系统活跃任务设置完毕")
        if state.active_task:
            logger.info("本次执行的活跃任务: %s", state.active_task.model_dump())
        if state.active_system_task:
            logger.info("本次执行的系统活跃任务: %s", state.active_system_task.model_dump())
        
    def _apply(
        self,
        command: CommandUnion,
        state: DialogueState,
        flow_list: FlowList
    ):
        match command:
            case StartFlowCommand():
                self._start_flow(command, state, flow_list)
            case SetSlotsCommand():
                self._set_slots(command, state)
            case ResumeFlowCommand():
                self._resume_flow(command, state, flow_list)
            case CancelFlowCommand():
                self._cancel_flow(state, flow_list)
            case _:
                raise ValueError(f"unknown command: {command}")

    def _start_flow(
        self,
        command: StartFlowCommand,
        state: DialogueState,
        flow_list: FlowList
    ):
        # 每次启动新 flow 前，清除上一轮遗留的 system task，避免旧通知干扰本轮对话
        state.clear_active_system_task()
        active_task = state.active_task
        new_flow = flow_list.get_flow_by_id(command.flow)
        if not new_flow:
            raise ValueError(f"flow not found: {command.flow}")

        if active_task:
            # 当前有进行中的任务：挂起它，切换到新 flow，并触发"任务被打断"的系统通知
            interrupted_flow = flow_list.get_flow_by_id(active_task.flow_id)
            system_interrupted_flow = flow_list.get_flow_by_id("system_task_interrupted")

            # 提前校验，确保状态变更前所有依赖都可用（避免中途失败导致状态不一致）
            if not interrupted_flow:
                raise ValueError(f"flow not found: {active_task.flow_id}")
            if not system_interrupted_flow:
                raise ValueError("system flow 'system_task_interrupted' not configured")

            state.interrupt_task(active_task)
            state.start_new_task(
                TaskContext(
                    flow_id=command.flow,
                    step_id=new_flow.get_start_step().id
                )
            )
            state.add_system_task(
                InterruptedSystemContext(
                    flow_id="system_task_interrupted",
                    step_id=system_interrupted_flow.get_start_step().id,
                    interrupted_flow_id=active_task.flow_id,
                    interrupted_flow_name=interrupted_flow.name,
                    started_flow_id=new_flow.id,
                    started_flow_name=new_flow.name
                )
            )
        else:
            # 当前没有进行中的任务：直接启动新 flow，并触发"任务已开始"的系统通知
            state.start_new_task(
                TaskContext(
                    flow_id=command.flow,
                    step_id=new_flow.get_start_step().id
                )
            )
            system_started_flow = flow_list.get_flow_by_id("system_task_started")
            if not system_started_flow:
                raise ValueError("system flow 'system_task_started' not configured")

            state.add_system_task(
                StartedSystemContext(
                    flow_id="system_task_started",
                    step_id=system_started_flow.get_start_step().id,
                    started_flow_id=new_flow.id,
                    started_flow_name=new_flow.name
                )
            )
    def _set_slots(
        self,
        command: SetSlotsCommand,
        state: DialogueState
    ):
        if state.active_task:
            state.set_slots(command.slots)
    
    def _resume_flow(
        self,
        command: ResumeFlowCommand,
        state: DialogueState,
        flow_list: FlowList
    ):
        new_flow = flow_list.get_flow_by_id(command.flow)
        if not new_flow:
            raise ValueError(f"flow not found: {command.flow}")
        active_task = state.active_task
        if active_task:
            # 目标 flow 已经是当前活跃任务，无需任何操作
            if active_task.flow_id == new_flow.id:
                return
            else:
                # 交叉 resume：当前任务挂起，切换到目标 flow 的暂停进度，复用"打断"通知
                state.interrupt_task(active_task)
                state.resume_task(new_flow.id)
                interrupted_system_flow = flow_list.get_flow_by_id("system_task_interrupted")
                if not interrupted_system_flow:
                    raise ValueError("system flow 'system_task_interrupted' not configured")
                active_flow = flow_list.get_flow_by_id(active_task.flow_id)
                if not active_flow:
                    raise ValueError(f"flow not found: {active_task.flow_id}")
                state.add_system_task(
                    InterruptedSystemContext(
                        flow_id="system_task_interrupted",
                        step_id=interrupted_system_flow.get_start_step().id,
                        interrupted_flow_id=active_task.flow_id,
                        interrupted_flow_name=active_flow.name,
                        started_flow_id=new_flow.id,
                        started_flow_name=new_flow.name
                    )
                )
        else:
            # 当前无活跃任务：直接从 paused_tasks 中恢复目标 flow 的历史进度
            state.resume_task(new_flow.id)
            system_task_resumed_flow = flow_list.get_flow_by_id("system_task_resumed")
            if not system_task_resumed_flow:
                raise ValueError("system flow 'system_task_resumed' not configured")
            state.add_system_task(
                ResumedSystemContext(
                    flow_id="system_task_resumed",
                    step_id=system_task_resumed_flow.get_start_step().id,
                    resumed_flow_id=new_flow.id,
                    resumed_flow_name=new_flow.name
                )
            )

    
    def _cancel_flow(
        self,
        state: DialogueState,
        flow_list: FlowList
    ):
        # 没有进行中的任务时静默忽略，cancel 视为幂等操作
        if state.active_task:
            # 提前校验，确保清除 active_task 前所有依赖都可用
            canceled_flow = flow_list.get_flow_by_id(state.active_task.flow_id)
            system_task_canceled_flow = flow_list.get_flow_by_id("system_task_canceled")
            state.cancel_task()
            if not canceled_flow:
                raise ValueError(f"flow not found: {state.active_task.flow_id}")
            if not system_task_canceled_flow:
                raise ValueError("system flow 'system_task_canceled' not configured")
            # 取消后不恢复 paused_task，由后续轮次的 resume 命令决定是否继续挂起的任务
            state.add_system_task(
                CanceledSystemContext(
                    flow_id="system_task_canceled",
                    step_id=system_task_canceled_flow.get_start_step().id,
                    canceled_flow_id=canceled_flow.id,
                    canceled_flow_name=canceled_flow.name
                )
            )



if __name__ == "__main__":
    start_command = StartFlowCommand(command="start_flow", flow="onboarding")
    set_slots_command = SetSlotsCommand(command="set_slots", slots={"order_number": "10001"})
    resume_command = ResumeFlowCommand(command="resume_flow", flow="order")
    cancel_command = CancelFlowCommand(command="cancel_flow")

    state = DialogueState(
        sender_id="user_001",
        active_task=None,
        focused_object=None,
        sessions=[],
        current_session_id=None,
        pending_turn=None
    )

    command_processor = CommandProcessor()
    command_processor.run([start_command], state, flow_list)