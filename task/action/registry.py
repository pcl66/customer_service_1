from task.action.base import Action


class ActionRegistry:
    def __init__(self):
        self.actions = {}
    
    def register(self, action: Action):
        self.actions[action.name] = action
    
    def get(self, name: str) -> Action:
        if name not in self.actions:
            raise KeyError(f"Unknown action '{name}'.")
        return self.actions[name]