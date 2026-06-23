from domain.messages import BotMessage, MessageType, UserMessage
from domain.state import Turn
from mock_data.dialogue_state import mock_dialogue_state

USER_PREFIX = "USER:"
BOT_PREFIX = "BOT:"


class HistoryBuilder:
    @staticmethod
    def build(turns: list[Turn]) -> str:
        """
        构建历史对话
        USER: <user_message>
        BOT: <bot_message>
        USER: <user_message>
        BOT: <bot_message>
        ...
        """

        history = []
        for turn in turns:
            user_message = turn.user_message
            parsed_user_message = HistoryBuilder.render_user_message(user_message)
            history.append(parsed_user_message)
            bot_messages = turn.bot_messages
            parsed_bot_messages = HistoryBuilder.render_bot_message(bot_messages)
            history.append(parsed_bot_messages)
        return "\n".join(history)

    @staticmethod
    def render_user_message(user_message: UserMessage) -> str:
        if user_message.type is MessageType.TEXT:
            return f"{USER_PREFIX} {user_message.text}" 
        else:
            return f"{USER_PREFIX} {user_message.object.model_dump_json()}"

    @staticmethod
    def render_bot_message(bot_messages: list[BotMessage]) -> str:
        bot_results = []
        for bot_msg in bot_messages:
            if bot_msg.text:
                bot_results.append(f"{BOT_PREFIX} {bot_msg.text}")
        return "\n".join(bot_results)






if __name__ == "__main__":
    history_builder = HistoryBuilder()
    history = history_builder.build(mock_dialogue_state.get_current_session().turns)
    print(history)
