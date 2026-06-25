from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.routers.chat_router import chat_router
from api.routers.tts_router import tts_router
from config.app_config import settings
from engine.engine_builder import engine_builder
from infrastructure.logging_config import setup_logging
from infrastructure.mysql_client import MysqlClient

setup_logging(settings.LOG_LEVEL, settings.LOG_DIR)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """管理应用生命周期：启动时创建单例，关闭时释放资源。"""
    # --- startup ---
    mysql_client = MysqlClient()
    session_factory = mysql_client.session_factory()
    dialogue_engine = engine_builder()

    # 将单例存入 app.state，供依赖函数读取
    app.state.mysql_client = mysql_client
    app.state.session_factory = session_factory
    app.state.dialogue_engine = dialogue_engine

    yield

    # --- shutdown ---
    await mysql_client.close()


app = FastAPI(lifespan=lifespan)

app.include_router(chat_router)
app.include_router(tts_router)
