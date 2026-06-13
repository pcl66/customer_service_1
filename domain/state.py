from typing import Any

from pydantic import BaseModel, Field

import json

from domain.context import SystemContext, TaskContext
from domain.messages import BotMessage, MessageObject, MessageType, UserMessage


class FocusedObject(BaseModel):
    type: str
    id: str
    title: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class Turn(BaseModel):
    turn_id: str
    user_message: UserMessage
    ai_message: list[BotMessage] = Field(default_factory=list)


class Session(BaseModel):
    session_id: str
    started_at: float
    last_activity_at: float
    closed_at: float | None = None
    turns: list[Turn] = Field(default_factory=list)


class DialogueState(BaseModel):
    sender_id: str
    active_task: TaskContext | None = None
    paused_tasks: list[TaskContext] = Field(default_factory=list)
    active_system_task: SystemContext | None = None
    focused_object: FocusedObject | None = None
    sessions: list[Session] = Field(default_factory=list)
    current_session_id: str | None = None
    pending_turn: Turn | None = None


if __name__ == "__main__":
    # 构造一个包含嵌套对象的 DialogueState
    state = DialogueState(
        sender_id="user_001",
        active_task=TaskContext(flow_id="order", step_id="confirm", slots={"item": "iPhone"}),
        focused_object=FocusedObject(type="product", id="p123", title="iPhone 16"),
        sessions=[
            Session(
                session_id="s1",
                started_at=1718000000.0,
                last_activity_at=1718000100.0,
                turns=[
                    Turn(
                        turn_id="t1",
                        user_message=UserMessage(
                            sender_id="user_001",
                            type=MessageType.TEXT,
                            text="我想买 iPhone",
                        ),
                        ai_message=[
                            BotMessage(text="好的，您想买哪一款？"),
                        ],
                    )
                ],
            )
        ],
        current_session_id="s1",
    )

    # ---------- 序列化 ----------
    dict_data = state.model_dump()
    json_str = state.model_dump_json(indent=2)
    print("=== model_dump() ===")
    print(json.dumps(dict_data, ensure_ascii=False, indent=2, default=str))
    print("\n=== model_dump_json() ===")
    print(json_str)

    # ---------- 反序列化 ----------
    state_from_dict = DialogueState.model_validate(dict_data)
    state_from_json = DialogueState.model_validate_json(json_str)
    print("\n=== 反序列化验证 ===")
    print(f"from dict  == 原始: {state == state_from_dict}")
    print(f"from json  == 原始: {state == state_from_json}")
    print(state_from_dict.active_task)
