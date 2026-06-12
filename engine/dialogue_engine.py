from domain.messages import ProcessResult, UserMessage
from domain.state import DialogueState


class DialogueEngine:
    def __init__(self):
        pass

    def process_message(self, dialogue_state: DialogueState, user_message: UserMessage) -> ProcessResult:
        pass