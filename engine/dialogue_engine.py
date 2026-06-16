import time
from domain.messages import BotMessage, MessageType, ProcessResult, UserMessage
from domain.state import DialogueState
from knowledge.intents import KNOWLEDGE_INTENTS
from plan.plan_validator import PlanValidator
from plan.planner import Planner
from plan.turn_plan import TurnPlan
from task.flow.loader import flow_list


class DialogueEngine:
    def __init__(
        self,
        planner: Planner,
        plan_validator: PlanValidator
    ):
        self.planner = planner
        self.plan_validator = plan_validator

    async def process_message(
        self,
        dialogue_state: DialogueState,
        user_message: UserMessage
    ) -> ProcessResult:
        # 1. 处理 session
        self._prepare_session(dialogue_state)

        # 2. 处理 turn
        self._prepare_turn(dialogue_state, user_message)

        # 3. 判断 文本 或 focused_object 处理不同情况
        msgs = await self._dispatch_message(dialogue_state, user_message)

        # 4. commit turn
        dialogue_state.commit_turn()

        # 5. return
        return ProcessResult(
            sender_id=user_message.sender_id,
            messages_id=user_message.message_id,
            messages=msgs
        )

    def _prepare_session(self, dialogue_state: DialogueState) -> None:
        current_session = dialogue_state.get_current_session()
        if current_session is None:
            # 当前没有 session，则创建一个
            dialogue_state.start_session()
            return
        else:
            # 当前有 session，则检查是否需要关闭
            now = time.time()
            if now - current_session.last_activity_at > 60 * 60:
                # 如果 session 已经超过 1 小时没有活动，则关闭
                dialogue_state.close_session()
                dialogue_state.reset_running_state()
                dialogue_state.start_session()
            else:
                # 如果 session 活动时间在 1 小时以内，则更新活动时间
                current_session.last_activity_at = now
        return

    def _prepare_turn(
        self,
        dialogue_state: DialogueState,
        user_message: UserMessage
    ):
        dialogue_state.start_turn(user_message=user_message)

    async def _dispatch_message(
        self,
        dialogue_state: DialogueState,
        user_message: UserMessage
    ) -> list[BotMessage]:
        # TODO 
        if user_message.type is MessageType.TEXT:
            msgs = await self._handle_text_message(dialogue_state, user_message)
        else:
            msgs = self._handle_object_message(dialogue_state, user_message)
        return msgs

    def _handle_object_message(
        self, 
        dialogue_state: DialogueState,
        user_message: UserMessage
    ) -> list[BotMessage]:
        pass
        # TODO 1. 解析 object 为 Commands
        # TODO 2. 校验 Commands 澄清意图
        # TODO 3. 执行 Commands Task 得到 list[BotMessage]

    async def _handle_text_message(
        self,
        dialogue_state: DialogueState,
        user_message: UserMessage
    ) -> list[BotMessage]:
        pass
        # 1. 预测 得到 commands
        turn_plan: TurnPlan = self.planner.predict_commands(dialogue_state, flow_list, KNOWLEDGE_INTENTS)

        # TODO 2. 校验 commands
        verify_result =self.plan_validator.validate(dialogue_state, turn_plan, flow_list, KNOWLEDGE_INTENTS)

        # TODO 3. 澄清意图

        # TODO 4. 执行 commands [ Task / Knowledge / Chitchat ] 得到 list[BotMessage]