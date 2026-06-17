from chitchat.chitchat_handler import ChitchatHandler
from clarify.clarify_responder import ClarifyResponder
from engine.dialogue_engine import DialogueEngine
from knowledge.knowledge_handler import KnowledgeHandler
from plan.plan_validator import PlanValidator
from plan.planner import Planner
from task.flow.task_handler import TaskHandler


def engine_builder() -> DialogueEngine:
    return DialogueEngine(
        planner=Planner(),
        plan_validator=PlanValidator(),
        clarify_responder=ClarifyResponder(),
        task_handler=TaskHandler(),
        knowledge_handler=KnowledgeHandler(),
        chitchat_handler=ChitchatHandler(),
    )