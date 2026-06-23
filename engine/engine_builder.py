from chitchat.chitchat_handler import ChitchatHandler
from chitchat.chitchat_responder import ChitchatResponder
from clarify.clarify_responder import ClarifyResponder
from engine.dialogue_engine import DialogueEngine
from knowledge.knowledge_handler import KnowledgeHandler, build_knowledge_handler
from plan.plan_validator import PlanValidator
from plan.planner import Planner
from task.action.builder import build_action_runner
from task.action.registry import ActionRegistry
from task.commands.processor import CommandProcessor
from task.flow.executor import FlowExecutor
from task.flow.task_handler import TaskHandler


def engine_builder() -> DialogueEngine:
    return DialogueEngine(
        planner=Planner(),
        plan_validator=PlanValidator(),
        clarify_responder=ClarifyResponder(),
        task_handler=TaskHandler(
            command_processor=CommandProcessor(),
            action_runner=build_action_runner(ActionRegistry()),
            flow_executor=FlowExecutor(),
        ),
        knowledge_handler=build_knowledge_handler(),
        chitchat_handler=ChitchatHandler(ChitchatResponder()),
    )