from domain.state import DialogueState
from knowledge.intents import KnowledgeIntent
from plan.clarify import ClarifyReason, TurnPlanValidationResult
from plan.turn_plan import TurnPlan
from task.commands.models import CancelFlowCommand, ResumeFlowCommand, SetSlotsCommand, StartFlowCommand
from task.flow.models import FlowList


class PlanValidator:
    def validate(
        self,
        dialogue_state: DialogueState,
        turn_plan: TurnPlan,
        flow_list: FlowList,
        intents: dict[str, KnowledgeIntent]

    ) -> TurnPlanValidationResult:
        active_tracks = []
        if turn_plan.task is not None:
            active_tracks.append("task")
        if turn_plan.knowledge is not None:
            active_tracks.append("knowledge")
        if turn_plan.chitchat is not None:
            active_tracks.append("chitchat")
        
        if len(active_tracks) > 1:
            return self._reject(ClarifyReason.MULTIPLE_TRACKS)
        if len(active_tracks) == 0:
            return self._reject(ClarifyReason.MISSING_TRACK)
        
        active_track = active_tracks[0]

        if active_track == "task":
            return self.validate_task(turn_plan, flow_list)
        if active_track == "knowledge":
            return self.validate_knowledge(dialogue_state, turn_plan, intents)
        return TurnPlanValidationResult(valid=True)

        
        
    def _reject(self, reason: ClarifyReason) -> TurnPlanValidationResult:
        return TurnPlanValidationResult(
            valid=False,
            reason=reason
        )

    def validate_task(self, turn_plan: TurnPlan, flow_list: FlowList) -> TurnPlanValidationResult:
        task = turn_plan.task
        
        # 1. 命令不存在
        if not task.commands:
            return self._reject(ClarifyReason.MISSING_TASK_COMMANDS)

        # 2. 不支持的命令
        allow_commands = (StartFlowCommand, SetSlotsCommand, ResumeFlowCommand, CancelFlowCommand)
        for command in task.commands:
            if not isinstance(command, allow_commands):
                return self._reject(ClarifyReason.INVALID_TASK_COMMANDS)
        # 3. 多个任务流
        if len([cmd for cmd in task.commands if isinstance(cmd, StartFlowCommand)]) > 1:
            return self._reject(ClarifyReason.MULTIPLE_TASK_FLOWS)

        # 4. 不支持的任务流
        start_flow_command = None
        for command in task.commands:
            if isinstance(command, StartFlowCommand):
                start_flow_command = command
                break
        if start_flow_command:
            start_flow_flow_id = start_flow_command.flow
            if not flow_list.get_flow_by_id(start_flow_flow_id):
                return self._reject(ClarifyReason.UNKNOWN_TASK_FLOW)

        return TurnPlanValidationResult(valid=True)

    def validate_knowledge(
        self,
        dialogue_state: DialogueState,
        turn_plan: TurnPlan,
        intents: dict[str, KnowledgeIntent]
    ) -> TurnPlanValidationResult:
        knowledge_plan = turn_plan.knowledge
        if knowledge_plan is None or not knowledge_plan.intents:
            return self._reject(ClarifyReason.MISSING_KNOWLEDGE_INTENT)

        focused_object = dialogue_state.focused_object
        for intent in knowledge_plan.intents:
            intent_meta = intents[intent]
            required_object = intent_meta.requires_object
            if required_object is not None:
                if focused_object is None or focused_object.type != required_object:
                    return self._reject(ClarifyReason.MISSING_FOCUSED_OBJECT)

        return TurnPlanValidationResult(valid=True)
