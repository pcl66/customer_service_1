import asyncio
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio.session import AsyncSession

from domain.messages import UserMessage
from domain.state import DialogueState
from infrastructure.mysql_client import MysqlClient
from models.dialogue_state import DialogueState as DialogueStateModel

class DialogueStateRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def load_state(self, sender_id: str) -> DialogueState:
        sql = select(DialogueStateModel).where(DialogueStateModel.sender_id == sender_id)
        result = await self.session.scalar(sql)
        if result:
            state_json = result.state_json
            dialogue_state = DialogueState.model_validate_json(state_json)
            return dialogue_state
        else:
            return DialogueState(sender_id=sender_id)

    async def save_state(self, dialogue_state: DialogueState):
        """更新或者插入dialogue_state记录
        """
        model = DialogueStateModel(
            sender_id=dialogue_state.sender_id,
            state_json=dialogue_state.model_dump_json(),
        )
        await self.session.merge(model)

    async def clear_all(self) -> int:
        result = await self.session.execute(delete(DialogueStateModel))
        return result.rowcount or 0


async def test_load():
    mysql_client = MysqlClient()
    session_factory = mysql_client.session_factory()
    async with session_factory() as session:
        # 读取验证
        dialouge_state_repository = DialogueStateRepository(session)
        result = await dialouge_state_repository.load_state("user_001")
        print(result.sender_id)

async def test_save():
    mysql_client = MysqlClient()
    session_factory = mysql_client.session_factory()
    async with session_factory() as session:
        async with session.begin():
            dialouge_state_repository = DialogueStateRepository(session)
            await dialouge_state_repository.save_state(DialogueState(sender_id="user_002"))

if __name__ == "__main__":
    # asyncio.run(test_load())
    asyncio.run(test_save())