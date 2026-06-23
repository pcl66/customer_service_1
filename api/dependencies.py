from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from engine.dialogue_engine import DialogueEngine
from repository.dialogue_state_repository import DialogueStateRepository
from service.dialogue_service import DialogueService


async def get_db_session(request: Request):
    """提供一个异步数据库 session，请求结束后自动关闭。"""
    session_factory = request.app.state.session_factory
    async with session_factory() as session:
        async with session.begin():
            yield session


def get_dialogue_engine(request: Request) -> DialogueEngine:
    """从 app.state 获取 dialogue_engine 单例。"""
    return request.app.state.dialogue_engine


def get_dialogue_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
    engine: Annotated[DialogueEngine, Depends(get_dialogue_engine)],
) -> DialogueService:
    """组装 DialogueService，注入 repository 和 engine。"""
    repository = DialogueStateRepository(session)
    return DialogueService(repository, engine)
