from fastapi import APIRouter

from api.schema import BotMessage, ChatHistoryResponse, ChatRequest, ChatResponse, HistoryMessage


chat_router = APIRouter()


@chat_router.post("/api/chat")
def chat(chat_request: ChatRequest) -> ChatResponse:
    return ChatResponse(
        sender_id="user_001",
        message_id="msg_001",
        messages=[
            BotMessage(text="你好")
        ]
    )



@chat_router.get("/api/chat/history")
def chat_history(sender_id: str) -> ChatHistoryResponse:
    return ChatHistoryResponse(
        sender_id=sender_id,
        messages=[
            HistoryMessage(role="user", text="你好"),
            HistoryMessage(role="bot", text="我不好")
        ]
    )