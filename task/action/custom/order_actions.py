from typing import Any

from config.app_config import settings
from domain.state import DialogueState
from infrastructure.http_client import http_client
from task.action.base import Action, ActionResult


class ActionLookupOrderStatus(Action):
    name: str = "action_lookup_order_status"

    async def run(self, state: DialogueState, kwargs: dict[str, Any]) -> ActionResult:
        order_number = _get_order_number(state)
        order_payload = await _fetch_order(order_number)
        order_status = _read_first(order_payload, "status_desc", "status", default="未知")
        order_summary = _build_order_summary(order_payload)

        return ActionResult(
            slot_updates={
                "order_status": order_status,
                "order_summary": order_summary,
            }
        )


class ActionLookupLogistics(Action):
    name: str = "action_lookup_logistics"

    async def run(self, state: DialogueState, kwargs: dict[str, Any]) -> ActionResult:
        order_number = _get_order_number(state)
        logistics_payload = await _fetch_logistics(order_number)

        return ActionResult(
            slot_updates={
                "logistics_company": _read_first(
                    logistics_payload, "logistics_company", "company", default="未知物流公司"
                ),
                "tracking_number": _read_first(
                    logistics_payload, "tracking_number", "tracking_no", "waybill_no", default="暂无"
                ),
                "logistics_status": _read_first(
                    logistics_payload, "status_desc", "status", default="暂无物流进度"
                ),
            }
        )


def _get_order_number(state: DialogueState) -> str:
    if state.active_task and state.active_task.slots.get("order_number"):
        return str(state.active_task.slots["order_number"])
    if state.focused_object and state.focused_object.type == "order":
        return state.focused_object.id
    raise ValueError("missing order_number slot")


async def _fetch_order(order_number: str) -> dict[str, Any]:
    url = f"{settings.COMMERCE_API_BASE_URL}/orders/{order_number}"
    response = await http_client.get(url)
    response.raise_for_status()
    return response.json().get("data", {})


async def _fetch_logistics(order_number: str) -> dict[str, Any]:
    url = f"{settings.COMMERCE_API_BASE_URL}/orders/{order_number}/logistics"
    response = await http_client.get(url)
    response.raise_for_status()
    return response.json().get("data", {})


def _read_first(payload: dict[str, Any], *keys: str, default: str) -> str:
    for key in keys:
        value = payload.get(key)
        if value is not None and value != "":
            return str(value)
    return default


def _build_order_summary(order_payload: dict[str, Any]) -> str:
    amount = order_payload.get("amount")
    created_at = order_payload.get("created_at")
    summary_parts = []
    if amount is not None:
        summary_parts.append(f"订单金额 {amount} 元")
    if created_at:
        summary_parts.append(f"下单时间 {created_at}")
    return "，".join(summary_parts)
