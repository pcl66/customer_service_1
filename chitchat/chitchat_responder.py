from langchain_core.prompts import PromptTemplate
from domain.messages import BotMessage, UserMessage
from domain.state import Turn
from infrastructure.llm_client import llm
from prompts.history_builder import HistoryBuilder
from langchain_core.output_parsers import StrOutputParser
from prompts.loader import load_prompt


class ChitchatResponder:
    async def respond(
        self,
        user_message: UserMessage,
        recent_turns: list[Turn]
    ) -> list[BotMessage]:
        parsed_user_message = HistoryBuilder.render_user_message(user_message)
        history = HistoryBuilder.build(recent_turns)

        prompt_text = load_prompt("chitchat_respond")
        prompt_template = PromptTemplate.from_template(template=prompt_text, template_format="jinja2")

        chain = prompt_template | llm | StrOutputParser()

        response = await chain.ainvoke({
            "user_message": parsed_user_message,
            "history": history
        })

        return [BotMessage(text=response)]