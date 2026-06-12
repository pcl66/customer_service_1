from sqlalchemy.ext.asyncio.session import AsyncSession

from domain.messages import UserMessage
from domain.state import DialogueState

class DialogueStateRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def load_state(self, sender_id: str) -> DialogueState:
        pass

    def save_state(self, dialogue_state: DialogueState):
        pass