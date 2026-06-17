from domain.state import DialogueState
from task.commands.models import CancelFlowCommand, Command, CommandUnion, ResumeFlowCommand, SetSlotsCommand, StartFlowCommand
from task.flow.loader import flow_list
from task.flow.models import FlowList


class CommandProcessor:
    def run(
        self,
        command_list: list[CommandUnion],
        state: DialogueState,
        flow_list: FlowList
    ):
        for command in command_list:
            self._apply(command, state, flow_list)
        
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
                self._set_slots(command, state, flow_list)
            case ResumeFlowCommand():
                self._resume_flow(command, state, flow_list)
            case CancelFlowCommand():
                self._cancel_flow(command, state, flow_list)
            case _:
                raise ValueError(f"unknown command: {command}")

    def _start_flow(
        self,
        command: StartFlowCommand,
        state: DialogueState,
        flow_list: FlowList
    ):
        pass
    
    def _set_slots(
        self,
        command: SetSlotsCommand,
        state: DialogueState,
        flow_list: FlowList
    ):
        pass
    
    def _resume_flow(
        self,
        command: ResumeFlowCommand,
        state: DialogueState,
        flow_list: FlowList
    ):
        pass
    
    def _cancel_flow(
        self,
        command: CancelFlowCommand,
        state: DialogueState,
        flow_list: FlowList
    ):
        pass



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