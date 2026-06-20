import time
import uuid
from chitchat.chitchat_handler import ChitchatHandler
from clarify.clarify_responder import ClarifyResponder
from domain.messages import BotMessage, MessageType, ProcessResult, UserMessage
from domain.state import DialogueState
from knowledge.intents import KNOWLEDGE_INTENTS
from knowledge.knowledge_handler import KnowledgeHandler
from plan.plan_validator import PlanValidator
from plan.planner import Planner
from plan.turn_plan import TurnPlan
from task.flow.loader import flow_list
from task.flow.task_handler import TaskHandler


class DialogueEngine:
    def __init__(
        self,
        planner: Planner,
        plan_validator: PlanValidator,
        clarify_responder: ClarifyResponder,
        task_handler: TaskHandler,
        knowledge_handler: KnowledgeHandler,
        chitchat_handler: ChitchatHandler
    ):
        self.planner = planner
        self.plan_validator = plan_validator
        self.clarify_responder = clarify_responder
        self.task_handler = task_handler
        self.knowledge_handler = knowledge_handler
        self.chitchat_handler = chitchat_handler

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

        # 4. update pending_turn.ai_message and commit turn
        dialogue_state.set_pending_turn_ai_message(msgs)
        dialogue_state.commit_turn()

        # 5. return
        return ProcessResult(
            sender_id=user_message.sender_id,
            message_id=user_message.message_id or str(uuid.uuid4()),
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
        # 1. 预测 得到 commands
        turn_plan: TurnPlan = await self.planner.predict_commands(dialogue_state, flow_list, KNOWLEDGE_INTENTS)

        # 2. 校验 commands
        verify_result =self.plan_validator.validate(dialogue_state, turn_plan, flow_list, KNOWLEDGE_INTENTS)

        # 3. 澄清意图
        if not verify_result.valid:
            msgs = await self.clarify_responder.respond(dialogue_state, verify_result.reason)
            return msgs

        # TODO 4. 执行 commands [ Task / Knowledge / Chitchat ] 得到 list[BotMessage]
        if turn_plan.task is not None:
            msgs = await self.task_handler.execute(dialogue_state, commands=turn_plan.task.commands)
            return msgs
        elif turn_plan.knowledge is not None:
            # TODO
            msgs = await self.knowledge_handler.execute(dialogue_state, turn_plan.knowledge)
            return msgs
        elif turn_plan.chitchat is not None:
            # TODO
            msgs = await self.chitchat_handler.execute(dialogue_state, turn_plan.chitchat)
            return msgs