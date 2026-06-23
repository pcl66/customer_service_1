from domain.messages import BotMessage
from domain.state import DialogueState
from knowledge import knowledge_responder
from knowledge.intents import KNOWLEDGE_INTENTS
from knowledge.knowledge_registry import KnowledgeRegistry
from knowledge.knowledge_responder import KnowledgeResponder
from knowledge.providers import FAQProvider, KnowledgeContent, OrderAPIProvider, ProductProvider, RAGProvider


class KnowledgeHandler:
    def __init__(
        self,
        knowledge_registry: KnowledgeRegistry,
        knowledge_responder: KnowledgeResponder
    ):
        self.knowledge_registry = knowledge_registry
        self.knowledge_responder = knowledge_responder
    async def execute(
        self,
        state: DialogueState,
        intents: list[str]
    ) -> list[BotMessage]:
        user_message = state.pending_turn.user_message
        recent_turns = state.get_current_session().turns[-5:]
        knowledge_chunks: list[KnowledgeContent] = []

        provider_ids = self._get_provider_ids(intents)
        for provider_id in provider_ids:
            provider = self.knowledge_registry.get_provider_by_id(provider_id)
            if provider is not None:
                knowledge_chunks.extend(await provider.retrieve(state))

        return await self.knowledge_responder.respond(user_message, recent_turns, knowledge_chunks)


    def _get_provider_ids(self, intents: list[str]) -> list[str]:
        provider_ids: list[str] = []
        for intent in intents:
            provider_ids.extend(KNOWLEDGE_INTENTS[intent].provider_ids)
        return list(set(provider_ids))

def build_knowledge_handler() -> KnowledgeHandler:
    knowledge_registry = KnowledgeRegistry()
    knowledge_registry.register([
        ProductProvider(),
        OrderAPIProvider(),
        FAQProvider(),
        RAGProvider()
    ])
    return KnowledgeHandler(
        knowledge_registry=knowledge_registry,
        knowledge_responder=KnowledgeResponder()
    )