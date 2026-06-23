from abc import ABC, abstractmethod
import asyncio
import json
from typing import Any

from pydantic import BaseModel

from config.app_config import settings
from domain.state import DialogueState, FocusedObject
from infrastructure.http_client import http_client

class KnowledgeContent(BaseModel):
    content: str


class KnowledgeProvider(ABC):
    name: str = ""

    @abstractmethod
    async def retrieve(self, state: DialogueState) -> list[KnowledgeContent]:
        pass

class FAQProvider(KnowledgeProvider):
    name: str = "faq.default"

    async def retrieve(self, state: DialogueState) -> list[KnowledgeContent]:
        return [KnowledgeContent(content="未查询到对应的问答")]

class RAGProvider(KnowledgeProvider):
    name: str = "rag.default"

    async def retrieve(self, state: DialogueState) -> list[KnowledgeContent]:
        return [KnowledgeContent(content="未查检索到对应的信息")]

class ProductProvider(KnowledgeProvider):
    name: str = "api.product"

    async def retrieve(self, state: DialogueState) -> list[KnowledgeContent]:
        product_id = state.focused_object.id
        data: dict[str, Any] = await self._get_product_info_by_id(product_id)
        text = json.dumps(data, ensure_ascii=False, indent=2)
        return [KnowledgeContent(content=f"商品信息:\n{text}")]

    async def _get_product_info_by_id(self, product_id: str) -> dict[str, Any]:
        url = f"{settings.COMMERCE_API_BASE_URL}/products/{product_id}"
        response = await http_client.get(url)
        return response.json().get("data", {})

class OrderAPIProvider(KnowledgeProvider):
    provider_id = 'api.order'

    async def retrieve(self, state: DialogueState) -> list[KnowledgeContent]:
        focused_object = state.focused_object
        order_number = focused_object.id

        order_payload, logistics_payload = await asyncio.gather(
            self._fetch_order(order_number),
            self._fetch_logistics(order_number),
        )

        return [
            KnowledgeContent(
                content="订单与物流信息：\n"
                        + json.dumps(
                    {
                        "order_number": order_number,
                        "order": order_payload,
                        "logistics": logistics_payload,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
        ]

    async def _fetch_order(self, order_number) -> dict[str, Any]:
        url = f"{settings.COMMERCE_API_BASE_URL}/orders/{order_number}"
        response = await http_client.get(url)
        return response.json()["data"]

    async def _fetch_logistics(self, order_number) -> dict[str, Any]:
        url = f"{settings.COMMERCE_API_BASE_URL}/orders/{order_number}/logistics"
        response = await http_client.get(url)
        return response.json().get("data", {})
            

if __name__ == "__main__":
    async def test():
        order_provider = OrderAPIProvider()
        product_provider = ProductProvider()
        state = DialogueState(
            sender_id="user_001",
            focused_object=FocusedObject(id="A20260408002", type="order")
        )
        content = await order_provider.retrieve(state)
        print(content)
        product_state = DialogueState(
            sender_id="user_001",
            focused_object=FocusedObject(id="SKU10001", type="product")
        )
        product_info = await product_provider.retrieve(product_state)
        print(product_info)

    asyncio.run(test())