from sqlalchemy import String, Text
from sqlalchemy.orm import mapped_column
from models.base import Base


class DialogueState(Base):
    __tablename__ = "dialogue_states"
    
    sender_id = mapped_column(String(255), primary_key=True, comment="用户唯一标识")

    state_json = mapped_column(Text, nullable=False, comment="完整对话状态 JSON")