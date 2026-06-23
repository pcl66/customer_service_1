from knowledge.providers import KnowledgeProvider


class KnowledgeRegistry:
    def __init__(self):
        self.providers = {}

    def register(self, provider_list: list[KnowledgeProvider]):
        for provider in provider_list:
            self.providers[provider.name] = provider
    
    def get_provider_by_id(self, name: str) -> KnowledgeProvider | None:
        return self.providers.get(name, None)