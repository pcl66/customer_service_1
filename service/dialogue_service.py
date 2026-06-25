from domain.messages import BotMessage, ProcessResult, UserMessage
from domain.state import DialogueState
from engine.dialogue_engine import DialogueEngine
from repository.dialogue_state_repository import DialogueStateRepository


class DialogueService:
    def __init__(
        self,
        dialogue_state_repository: DialogueStateRepository,
        dialogue_engine: DialogueEngine
    ):
        self.dialogue_state_repository = dialogue_state_repository
        self.dialogue_engine = dialogue_engine

    async def process_message(self, user_message: UserMessage) -> ProcessResult:
        """处理用户消息，返回处理结果。

        Args:
            user_message: 用户消息。

        Returns:
            处理结果。
        """
        # 1. dialogue_state_repository 根据 sender_id 获取历史消息
        dialogue_state: DialogueState = await self.dialogue_state_repository.load_state(user_message.sender_id)

        # 2. dialogue_engine 根据历史消息和用户消息
        process_result: ProcessResult = await self.dialogue_engine.process_message(dialogue_state, user_message)

        # 3. dialogue_state_repository 保存最新的消息
        await self.dialogue_state_repository.save_state(dialogue_state)

        # 4. 返回处理结果 ProcessResult
        return process_result
    
    async def load_history(self, sender_id: str) -> DialogueState:
        # 1. dialogue_state_repository 根据 sender_id 获取历史消息
        dialogue_state: DialogueState = await self.dialogue_state_repository.load_state(sender_id)
        return dialogue_state

    async def clear_all_states(self) -> int:
        return await self.dialogue_state_repository.clear_all()
