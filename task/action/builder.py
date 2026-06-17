import importlib
import inspect
import pkgutil
from task.action.base import Action
from task.action.builtin.ActionResponse import ActionResponse
from task.action.registry import ActionRegistry
from task.action.runner import ActionRunner

def register_builtin_action(registry: ActionRegistry) -> None:
    registry.register(ActionResponse())

def register_custom_action(registry: ActionRegistry) -> None:
    package = importlib.import_module("task.action.custom")

    for _, module_name, is_pkg in pkgutil.iter_modules(package.__path__, prefix=f"{package.__name__}."):
        if is_pkg:
            continue

        module = importlib.import_module(module_name)

        for _, obj in inspect.getmembers(module, inspect.isclass):
            if not issubclass(obj, Action) or obj is Action:
                continue
            if obj.__module__ != module.__name__:
                continue

            registry.register(obj())

def build_action_runner(registry: ActionRegistry) -> ActionRunner:
    register_builtin_action(registry)
    register_custom_action(registry)
    action_runner = ActionRunner(registry=registry)
    return action_runner