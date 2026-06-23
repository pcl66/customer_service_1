from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from domain.messages import BotMessage, UserMessage
from domain.state import Turn
from infrastructure.llm_client import llm
from knowledge.providers import KnowledgeContent
from prompts.history_builder import HistoryBuilder
from prompts.loader import load_prompt


class KnowledgeResponder:
    async def respond(
        self,
        user_message: UserMessage,
        recent_turns: list[Turn],
        knowledge_chunks: list[KnowledgeContent]
    ) -> list[BotMessage]:
        parsed_user_message = HistoryBuilder.render_user_message(user_message)
        history = HistoryBuilder.build(recent_turns)
        knowledge_content = "\n\n".join([chunk.content for chunk in knowledge_chunks])

        prompt_text = load_prompt("knowledge_respond")
        prompt_template = PromptTemplate.from_template(prompt_text, template_format="jinja2")
        
        chain = prompt_template | llm | StrOutputParser()

        response = await chain.ainvoke({
            "user_message": parsed_user_message,
            "history": history,
            "knowledge_content": knowledge_content
        })

        return [BotMessage(text=response)]