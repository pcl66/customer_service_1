"""
示例：Enum 不继承 str 时，json.dumps(model_dump()) 会产生错误结果

运行方式：
  uv run python examples/enum_str_mixin.py
"""

import json
from enum import Enum
from pydantic import BaseModel


class MessageType(str, Enum):       # 没有继承 str
    TEXT = "text"


class Message(BaseModel):
    type: MessageType


msg = Message(type=MessageType.TEXT)
print(msg.type == "text")

# model_dump() 返回的 dict 中，type 是枚举实例，不是字符串
d = msg.model_dump()

# json.dumps 遇到枚举实例不认识，要靠 default=str 兜底
# 但 str(MessageType.TEXT) 的结果是 "MessageType.TEXT"，不是期望的 "text"
print(json.dumps(d))   # {"type": "MessageType.TEXT"}  ← 错误！

# 修复方法一：改用 model_dump_json()，让 Pydantic 处理序列化
# print(msg.model_dump_json())        # {"type":"text"}               ← 正确

# 修复方法二：MessageType 继承 str，枚举实例本身就是字符串 "text"
# class MessageType(str, Enum): ...
