from typing import Any
from domain.messages import BotMessage
from domain.state import DialogueState
from task.action.base import Action, ActionResult


class ActionRecommendSimilarProducts(Action):
    name: str = "action_recommend_similar_products"

    async def run(self, state: DialogueState, kwargs: dict[str, Any]) -> ActionResult:
        product_id = state.active_task.slots.get("product_id", "")
        return ActionResult(messages=[BotMessage(text="抱歉，暂时无相似产品推荐" + product_id)])