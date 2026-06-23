from domain.context import CollectedSystemContext, InterruptedSystemContext, TaskContext
from domain.messages import BotMessage, MessageObject, MessageType, UserMessage
from domain.state import DialogueState, FocusedObject, Session, Turn

_order_object = MessageObject(
    type="order",
    id="ORD-20240601-88812",
    title="订单 ORD-20240601-88812",
    attributes={"status": "已发货", "total": 299},
)

mock_dialogue_state = DialogueState(
    sender_id="user_001",
    # 当前活跃任务：退款申请，订单号已收集，等待退款原因
    active_task=TaskContext(
        flow_id="refund_request",
        step_id="ask_refund_reason",
        slots={"order_number": "ORD-20240601-88812"},
    ),
    # 暂停任务：物流查询被退款申请中断，已查到物流信息但未展示
    paused_tasks=[
        TaskContext(
            flow_id="logistics_tracking",
            step_id="lookup_logistics",
            slots={"order_number": "ORD-20240601-88812"},
        ),
    ],
    # 系统任务：正在收集退款原因槽位
    active_system_task=CollectedSystemContext(
        step_id="ask_refund_reason",
        slot_name="refund_reason",
        response={"text": "请简单说一下退款原因。"},
    ),
    # 聚焦对象：当前操作的订单
    focused_object=FocusedObject(
        type="order",
        id="ORD-20240601-88812",
        title="订单 ORD-20240601-88812",
        attributes={"status": "已发货", "total": 299},
    ),
    sessions=[
        Session(
            session_id="session_001",
            started_at=1718000000.0,
            last_activity_at=1718000120.0,
            closed_at=1718003600.0,
            turns=[
                Turn(
                    turn_id="turn_001",
                    user_message=UserMessage(
                        sender_id="user_001",
                        type=MessageType.TEXT,
                        text="帮我查一下物流",
                        message_id="msg_001",
                    ),
                    bot_messages=[
                        BotMessage(text="好的，请告诉我你的订单号。"),
                    ],
                ),
            ],
        ),
        Session(
            session_id="session_002",
            started_at=1718010000.0,
            last_activity_at=1718010400.0,
            closed_at=None,
            turns=[
                Turn(
                    turn_id="turn_002",
                    user_message=UserMessage(
                        sender_id="user_001",
                        type=MessageType.OBJECT,
                        text="订单号是 ORD-20240601-88812",
                        object=_order_object,
                        message_id="msg_002",
                    ),
                    bot_messages=[
                        BotMessage(
                            text="收到，正在查询订单 ORD-20240601-88812 的物流情况……",
                            object=_order_object,
                        ),
                    ],
                ),
                Turn(
                    turn_id="turn_003",
                    user_message=UserMessage(
                        sender_id="user_001",
                        type=MessageType.TEXT,
                        text="等等，我要申请退款",
                        message_id="msg_003",
                    ),
                    bot_messages=[
                        BotMessage(
                            text="好的，我们先把物流查询放一放，开始帮你处理退款申请。已知你的订单号是 ORD-20240601-88812，请简单说一下退款原因。",
                            object=_order_object,
                        ),
                    ],
                ),
            ],
        ),
    ],
    current_session_id="session_002",
    # pending_turn：用户正在回复退款原因
    pending_turn=Turn(
        turn_id="turn_004",
        user_message=UserMessage(
            sender_id="user_001",
            type=MessageType.TEXT,
            text="商品质量有问题，收到时屏幕已经有划痕",
            message_id="msg_004",
        ),
        bot_messages=[],
    ),
)
