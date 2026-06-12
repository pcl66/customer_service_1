from langchain_openai import ChatOpenAI
from config.app_config import settings

llm = ChatOpenAI(
    model=settings.LLM_MODEL,
    base_url=settings.LLM_BASE_URL,
    api_key=settings.LLM_API_KEY,
    temperature=0.0,
)


if __name__ == "__main__":
    result = llm.invoke("你好")
    print(result)