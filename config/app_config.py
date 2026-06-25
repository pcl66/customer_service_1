from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Setting(BaseSettings):
    # LLM 配置
    LLM_MODEL: str = "qwen-plus"
    LLM_BASE_URL: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    LLM_API_KEY: str

    # 电商 API 配置
    COMMERCE_API_BASE_URL: str = "http://127.0.0.1:18081"

    # 数据库配置
    DATABASE_URL: str

    # 应用配置
    APP_HOST: str = "127.0.0.1"
    APP_PORT: int = 18082

    # MIMO 配置
    MIMO_API_KEY: str
    MIMO_BASE_URL: str
    MIMO_MODEL: str

    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_DIR: str = "logs"

    model_config = SettingsConfigDict(
        env_file=Path(__file__).parents[1] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

settings = Setting()

if __name__ == "__main__":
    print(settings.APP_HOST)
    print(settings.DATABASE_URL)
    # with open(Path(__file__).parents[1].resolve() / '.env', "r", encoding="utf-8") as f:
    #     result = f.read()
    #     print(result)
    print(Path("/clp/mylink/../foo"))
    print(Path("/clp/mylink/../foo").resolve())
    print(Path("/clp/mylink/../foo").absolute())