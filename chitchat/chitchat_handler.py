import asyncio
from chitchat.chitchat_responder import ChitchatResponder
from domain.messages import BotMessage
from domain.state import DialogueState
from mock_data.dialogue_state import mock_dialogue_state


class ChitchatHandler:
    def __init__(self, chitchat_responser: ChitchatResponder) -> None:
        self.chitchat_responder = chitchat_responser
    
    async def execute(
        self,
        state: DialogueState
    ) -> list[BotMessage]:
        pending_turn = state.pending_turn
        user_message = pending_turn.user_message
        recent_turns = state.get_current_session().turns[-5:]
        response = await self.chitchat_responder.respond(user_message, recent_turns)
        return response

async def test():
    chitchat_handler = ChitchatHandler(ChitchatResponder())
    response = await chitchat_handler.execute(mock_dialogue_state)
    print(response)


if __name__ == "__main__":
    asyncio.run(test())