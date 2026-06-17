from langchain_core.prompts import PromptTemplate
from domain.messages import BotMessage
from domain.state import DialogueState
from infrastructure.llm_client import llm
from plan.clarify import ClarifyReason
from prompts.history_builder import HistoryBuilder
from langchain_core.output_parsers import StrOutputParser
from prompts.loader import load_prompt


class ClarifyResponder:
    async def respond(
        self,
        dialogue_state: DialogueState,
        reason: ClarifyReason
    ) -> list[BotMessage]:
        clarify_message = self.build_clarify_message(reason, dialogue_state)
        focused_object = dialogue_state.focused_object and dialogue_state.focused_object.model_dump_json()
        history = HistoryBuilder.build(dialogue_state.get_current_session().turns[-10:])
        pending_turn = dialogue_state.pending_turn
        if pending_turn and pending_turn.user_message:
            user_message = pending_turn.user_message
        else:
            user_message = None
        clarify_context = {
            "user_message": user_message,
            "history": history,
            "focused_object": focused_object,
            "clarify_message": clarify_message,
            "reason": reason.value
        }
        template = load_prompt("clarify_respond")
        prompt_template = PromptTemplate(
            template=template,
            template_format="jinja2"
        )
        chain = prompt_template | llm | StrOutputParser()
        result = await chain.ainvoke(clarify_context)
        return [BotMessage(text=result)]


    def build_clarify_message(
            self,
            reason: ClarifyReason,
            state: DialogueState,
    ) -> str:
        if reason is ClarifyReason.MULTIPLE_TRACKS:
            return "你这次同时提到了多个方向。我们先处理一个，你想先办业务还是先咨询信息呢？"

        if reason is ClarifyReason.MISSING_FOCUSED_OBJECT:
            return "请先发送你想咨询的对象，我再继续帮你看。"

        if reason is ClarifyReason.MISSING_KNOWLEDGE_INTENT:
            return "你是想了解商品信息、订单信息，还是售后配送规则呢？"

        if reason is ClarifyReason.MISSING_TRACK:
            return "你是想先处理业务问题，还是先咨询信息呢？"

        if reason is ClarifyReason.MISSING_TASK_COMMANDS:
            return "你这次是想办理什么业务呢？比如查订单、查物流，或者申请退款。"

        if reason is ClarifyReason.OBJECT_REQUIRES_INTENT:
            focused_object = state.focused_object
            if focused_object is not None and focused_object.type == "order":
                return "我已经收到这个订单了。你想查订单状态、查物流，还是申请退款呢？"
            if focused_object is not None and focused_object.type == "product":
                return "我已经收到这个商品了。你想了解它的商品信息、发货情况，还是售后相关问题呢？"
            return "请告诉我你想对它做什么？"

        return "我还需要再确认一下你的意思，你可以换个更具体的说法告诉我。"


if __name__ == "__main__":
    import asyncio
    from domain.messages import MessageType, UserMessage
    from domain.state import DialogueState, FocusedObject, Session, Turn

    def make_state(focused_type: str | None = None) -> DialogueState:
        user_msg = UserMessage(sender_id="u1", type=MessageType.TEXT, text="测试消息")
        turn = Turn(turn_id="t1", user_message=user_msg)
        session = Session(session_id="s1", started_at=0.0, last_activity_at=0.0, turns=[turn])
        focused = FocusedObject(type=focused_type, id="obj1") if focused_type else None
        return DialogueState(
            sender_id="u1",
            focused_object=focused,
            sessions=[session],
            current_session_id="s1",
            pending_turn=turn,
        )

    clarify_responder = ClarifyResponder()

    # ===== build_clarify_message 各分支 =====
    cases = [
        (ClarifyReason.MULTIPLE_TRACKS,          None),
        (ClarifyReason.MISSING_FOCUSED_OBJECT,   None),
        (ClarifyReason.MISSING_KNOWLEDGE_INTENT, None),
        (ClarifyReason.MISSING_TRACK,            None),
        (ClarifyReason.MISSING_TASK_COMMANDS,    None),
        (ClarifyReason.OBJECT_REQUIRES_INTENT,   "order"),
        (ClarifyReason.OBJECT_REQUIRES_INTENT,   "product"),
        (ClarifyReason.OBJECT_REQUIRES_INTENT,   None),     # 无 focused_object，走兜底
        (ClarifyReason.INVALID_TASK_COMMANDS,    None),     # 未覆盖枚举，走兜底
    ]

    print("=== build_clarify_message ===")
    for reason, focused_type in cases:
        msg = clarify_responder.build_clarify_message(reason, make_state(focused_type))
        print(f"  [{reason.value}] focused={focused_type} → {msg}")

    # ===== respond 主流程（真实 LLM 调用）=====
    async def test_respond():
        print("\n=== respond（真实 LLM）===")
        state = make_state("order")
        result = await clarify_responder.respond(state, ClarifyReason.OBJECT_REQUIRES_INTENT)
        print(f"  返回消息数: {len(result)}")
        for msg in result:
            print(f"  bot: {msg.text}")

    asyncio.run(test_respond())