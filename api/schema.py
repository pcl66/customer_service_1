from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


class MessageObject(BaseModel):
    type: str
    id: str
    title: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


# ── POST /api/chat ────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    sender_id: str
    text: str | None = None
    object: MessageObject | None = None
    message_id: str | None = None

    @model_validator(mode="after")
    def text_or_object_required(self) -> "ChatRequest":
        if self.text is None and self.object is None:
            raise ValueError("text 和 object 至少需要传一个")
        return self


class BotMessage(BaseModel):
    text: str | None = None
    object: MessageObject | None = None


class ChatResponse(BaseModel):
    sender_id: str
    message_id: str
    messages: list[BotMessage]


# ── GET /api/chat/history ─────────────────────────────────────────────────────

class HistoryMessage(BaseModel):
    role: Literal["user", "bot"]
    text: str | None = None
    object: MessageObject | None = None


class ChatHistoryResponse(BaseModel):
    sender_id: str
    messages: list[HistoryMessage]


# ── DELETE /api/chat/states ───────────────────────────────────────────────────

class ClearDialogueStatesResponse(BaseModel):
    deleted_count: int


# ── POST /api/tts ─────────────────────────────────────────────────────────────

class TTSRequest(BaseModel):
    text: str
    voice: str = "Chloe"


class TTSResponse(BaseModel):
    audio_base64: str
