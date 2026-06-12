from sqlalchemy.ext.asyncio.session import AsyncSession


import asyncio
from sqlalchemy import Select, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import Session

from config.app_config import settings
from models.dialogue_state import DialogueState

mysql_engine = create_async_engine(settings.DATABASE_URL)

# sql 原生语句
async def query_example():
    async with mysql_engine.connect() as conn:
        result = await conn.execute(text("show tables;"))
        rows = result.fetchall()
        print(rows)
    await mysql_engine.dispose()

class MysqlClient:
    def __init__(self):
        self.engine = create_async_engine(settings.DATABASE_URL)
    def session_factory(self):
        return async_sessionmaker[AsyncSession](self.engine)

    async def close(self):
        await self.engine.dispose()

async def query_example_session():
    mysql_client = MysqlClient()
    session_factory = mysql_client.session_factory()
    async with session_factory() as session:
        stmt = Select(DialogueState)
        users = await session.scalars(stmt)
        print(users.all())
    await mysql_client.close()

async def test():
    await query_example()
    await query_example_session()

if __name__ == "__main__":
    asyncio.run(test())
