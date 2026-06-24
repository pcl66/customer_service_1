import logging
import time
import uuid
from chitchat.chitchat_handler import ChitchatHandler
from clarify.clarify_responder import ClarifyResponder
from domain.messages import BotMessage, MessageType, ProcessResult, UserMessage
from domain.state import DialogueState, FocusedObject
from infrastructure.logging_config import (
    bind_turn_context,
    clear_turn_context,
    log_turn_end,
    log_turn_start,
)
from knowledge.intents import KNOWLEDGE_INTENTS
from knowledge.knowledge_handler import KnowledgeHandler
from plan.clarify import ClarifyReason
from plan.plan_validator import PlanValidator
from plan.planner import Planner
from plan.turn_plan import TurnPlan
from task.commands.models import CommandUnion, SetSlotsCommand
from task.flow.loader import flow_list
from task.flow.models import FlowList
from task.flow.steps import CollectSlotStep
from task.flow.task_handler import TaskHandler

logger = logging.getLogger(__name__)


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

        turn_id = dialogue_state.pending_turn.turn_id
        bind_turn_context(turn_id=turn_id, sender_id=user_message.sender_id)
        log_turn_start(
            logger,
            turn_id=turn_id,
            sender_id=user_message.sender_id,
            user_message=user_message,
        )

        try:
            # 3. 判断 文本 或 focused_object 处理不同情况
            msgs = await self._dispatch_message(dialogue_state, user_message)

            # 4. update pending_turn.bot_messages and commit turn
            dialogue_state.set_pending_turn_bot_messages(msgs)
            dialogue_state.commit_turn()

            log_turn_end(logger, turn_id=turn_id, bot_messages=msgs)

            # 5. return
            return ProcessResult(
                sender_id=user_message.sender_id,
                message_id=user_message.message_id or str(uuid.uuid4()),
                messages=msgs
            )
        finally:
            clear_turn_context()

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
            logger.info("用户输入了文本")
            msgs = await self._handle_text_message(dialogue_state, user_message)
        else:
            logger.info("用户点击了卡片")
            msgs = await self._handle_object_message(dialogue_state, user_message)
        return msgs

    async def _handle_object_message(
        self, 
        dialogue_state: DialogueState,
        user_message: UserMessage
    ) -> list[BotMessage]:
        if user_message.object is not None:
            dialogue_state.set_focused_object(
                FocusedObject.model_validate(user_message.object.model_dump())
            )
        else:
            return []
        # TODO 1. 解析 object 为 Commands
        commands = self._resolve_obj_2_commands(dialogue_state, user_message, flow_list)
        if commands:
            msgs = await self.task_handler.execute(dialogue_state, commands=commands)
        elif dialogue_state.get_current_task() is not None:
            msgs = await self.task_handler.execute(dialogue_state, commands=[])
        else:
            msgs = await self.clarify_responder.respond(dialogue_state, ClarifyReason.OBJECT_REQUIRES_INTENT)
        return msgs

    def _resolve_obj_2_commands(
        self,
        dialogue_state: DialogueState,
        user_message: UserMessage,
        flow_list: FlowList
    ) -> list[CommandUnion]:
        obj = user_message.object
        if obj is None:
            return []
        object_type = obj.type
        if object_type == "order":
            if self._flow_has_unfilled_collect_slot(dialogue_state, flow_list, "order_number"):
                return [SetSlotsCommand(command="set_slots", slots={"order_number": obj.id})]

            return []

        # 3. 判读对象的类型
        if object_type == "product":
            if self._flow_has_unfilled_collect_slot(dialogue_state, flow_list, "product_id"):
                return [SetSlotsCommand(command="set_slots", slots={"product_id": obj.id})]
            return []

        return []

    def _flow_has_unfilled_collect_slot(
        self, state: DialogueState,
        flows: FlowList,
        slot_name: str
    ) -> bool:

        # 1. 获取活跃任务
        active_task = state.active_task

        # 2. 是否存在活跃任务-----(澄清)
        if active_task is None:
            return False

        # 3. 从活跃任务中获取流程
        flow_id = active_task.flow_id
        flow = flows.get_flow_by_id(flow_id)
        if flow is None:
            return False

        # 4. 判断该流程中的上下文当前槽位是否已经填过
        if active_task.slots.get(slot_name):
            return False

        for step in flow.steps:
            if isinstance(step, CollectSlotStep) and step.slot_name == slot_name:
                return True

        return False

    async def _handle_text_message(
        self,
        dialogue_state: DialogueState,
        user_message: UserMessage
    ) -> list[BotMessage]:
        # 1. 预测 得到 commands
        turn_plan: TurnPlan = await self.planner.predict_commands(dialogue_state, flow_list, KNOWLEDGE_INTENTS)
        logger.info("预测的 commands: %s", turn_plan.model_dump())

        # 2. 校验 commands
        verify_result =self.plan_validator.validate(dialogue_state, turn_plan, flow_list, KNOWLEDGE_INTENTS)
        logger.info("校验结果: %s", verify_result.model_dump())
        # 3. 澄清意图
        if not verify_result.valid:
            logger.info("进入澄清流程")
            msgs = await self.clarify_responder.respond(dialogue_state, verify_result.reason)
            return msgs

        # TODO 4. 执行 commands [ Task / Knowledge / Chitchat ] 得到 list[BotMessage]
        if turn_plan.task is not None:
            logger.info("进入任务执行轨道")
            msgs = await self.task_handler.execute(dialogue_state, commands=turn_plan.task.commands)
            return msgs
        elif turn_plan.knowledge is not None:
            # TODO
            logger.info("进入知识库检索轨道")
            msgs = await self.knowledge_handler.execute(dialogue_state, turn_plan.knowledge.intents)
            return msgs
        elif turn_plan.chitchat is not None:
            logger.info("进入闲聊轨道")
            msgs = await self.chitchat_handler.execute(dialogue_state)
            return msgs