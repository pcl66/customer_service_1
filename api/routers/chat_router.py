import uuid
from fastapi import APIRouter

from api.schema import BotMessage, ChatHistoryResponse, ChatRequest, ChatResponse, HistoryMessage
from domain.messages import MessageObject, MessageType, ProcessResult, UserMessage
from engine.engine_builder import engine_builder
from infrastructure.mysql_client import MysqlClient
from repository.dialogue_state_repository import DialogueStateRepository
from service.dialogue_service import DialogueService


chat_router = APIRouter()


def _build_user_message(chat_request: ChatRequest) -> UserMessage:
    """将 API 请求体转换为领域层的 UserMessage 对象。

    若请求未提供 message_id，则自动生成一个 UUID。
    消息类型根据是否有 text 字段判断：有文本为 TEXT，否则为 OBJECT。

    Args:
        chat_request: 来自客户端的聊天请求体。

    Returns:
        构造好的 UserMessage 领域对象。
    """
    return UserMessage(
        sender_id=chat_request.sender_id,
        message_id=chat_request.message_id or str(uuid.uuid4()),
        text=chat_request.text,
        type=MessageType.TEXT if chat_request.text else MessageType.OBJECT,
        object=MessageObject(
            id=chat_request.object.id,
            type=chat_request.object.type,
            title=chat_request.object.title,
            attributes=chat_request.object.attributes,
        ) if chat_request.object else None,
    )

def _build_chat_response(process_result: ProcessResult) -> ChatResponse:
    """将领域层的 ProcessResult 转换为 API 响应体 ChatResponse。

    遍历处理结果中的每条消息，逐一映射为 BotMessage，
    若消息携带对象（object），则同步转换为 MessageObject。

    Args:
        process_result: 领域层返回的消息处理结果。

    Returns:
        构造好的 ChatResponse API 响应体。
    """
    return ChatResponse(
        sender_id=process_result.sender_id,
        message_id=process_result.message_id,
        messages=[
            BotMessage(
                text=message.text,
                object=MessageObject(
                    id=message.object.id,
                    type=message.object.type,
                    title=message.object.title,
                    attributes=message.object.attributes,
                ) if message.object else None,
            ) for message in process_result.messages
        ]
    )


@chat_router.post("/api/chat")
async def chat(chat_request: ChatRequest) -> ChatResponse:
    # 转化为用户消息
    user_message = _build_user_message(chat_request)

    # 处理用户消息
    mysql_client = MysqlClient()
    session_factory = mysql_client.session_factory()
    async with session_factory() as session:
        dialogue_state_repository = DialogueStateRepository(session)
        dialogue_service = DialogueService(dialogue_state_repository, engine_builder())
        process_result = await dialogue_service.process_message(user_message)

    # 转化为响应消息
    chat_response = _build_chat_response(process_result)

    return chat_response



@chat_router.get("/api/chat/history")
def chat_history(sender_id: str) -> ChatHistoryResponse:
    return ChatHistoryResponse(
        sender_id=sender_id,
        messages=[
            HistoryMessage(role="user", text="你好"),
            HistoryMessage(role="bot", text="我不好")
        ]
    )