from typing import Any
import time
import uuid
from pydantic import BaseModel, Field

import json

from domain.context import SystemContextUnion, TaskContext
from domain.messages import BotMessage, MessageObject, MessageType, UserMessage


class FocusedObject(BaseModel):
    type: str
    id: str
    title: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class Turn(BaseModel):
    turn_id: str
    user_message: UserMessage
    bot_messages: list[BotMessage] = Field(default_factory=list)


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
    active_system_task: SystemContextUnion | None = None
    focused_object: FocusedObject | None = None
    sessions: list[Session] = Field(default_factory=list)
    current_session_id: str | None = None
    pending_turn: Turn | None = None

    def set_focused_object(self, focused_object: FocusedObject) -> None:
        self.focused_object = focused_object

    # =========== session ===========
    def get_current_session(self) -> Session | None:
        for session in self.sessions:
            if session.session_id == self.current_session_id:
                return session
        return None
    
    def start_session(self) -> None:
        now = time.time()
        session = Session(
            session_id=str(uuid.uuid4()),
            started_at=now,
            last_activity_at=now
        )
        self.sessions.append(session)
        self.current_session_id = session.session_id

    def close_session(self) -> None:
        current_session = self.get_current_session()
        if current_session is not None:
            current_session.closed_at = time.time()
            self.current_session_id = None

    def reset_running_state(self) -> None:
        self.active_task = None
        self.paused_tasks = []
        self.active_system_task = None
        self.focused_object = None
        self.current_session_id = None
        self.pending_turn = None
    
    # =========== turn ===========
    def start_turn(self, user_message: UserMessage) -> None:
        turn = Turn(
            turn_id=str(uuid.uuid4()),
            user_message=user_message,
            bot_messages=[]
        )
        self.pending_turn = turn

    def set_pending_turn_bot_messages(self, bot_messages: list[BotMessage]) -> None:
        if self.pending_turn is not None:
            self.pending_turn.bot_messages.extend(bot_messages)
    
    def commit_turn(self) -> None:
        current_session = self.get_current_session()
        if current_session is not None and self.pending_turn is not None:
            current_session.turns.append(self.pending_turn)
            self.pending_turn = None

    # =========== task ===========
    def get_current_task(self) -> SystemContextUnion | TaskContext | None:
        return self.active_system_task or self.active_task

    def clear_active_system_task(self) -> None:
        self.active_system_task = None
    
    def cancel_task(self) -> None:
        self.active_task = None
        self.active_system_task = None

    def interrupt_task(self, task: TaskContext) -> None:
        self.paused_tasks.append(task)
        self.active_task = None

    def start_new_task(self, task: TaskContext) -> None:
        self.active_task = task
    
    def add_system_task(self, system_task: SystemContextUnion) -> None:
        self.active_system_task = system_task

    def set_slots(self, slots: dict[str, Any]) -> None:
        if self.active_task:
            self.active_task.slots.update(slots)

    def resume_task(self, flow_id: str) -> None:
        for task in self.paused_tasks:
            if task.flow_id == flow_id:
                self.paused_tasks.remove(task)
                self.active_task = task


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
                        bot_messages=[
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
