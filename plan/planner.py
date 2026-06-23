import asyncio
import json
from typing import Any

from langchain_core.prompts import PromptTemplate
from domain.state import DialogueState
from knowledge.intents import KNOWLEDGE_INTENTS
from knowledge.intents import KnowledgeIntent
from mock_data.dialogue_state import mock_dialogue_state
from plan.turn_plan import TurnPlan
from prompts.history_builder import HistoryBuilder
from prompts.loader import load_prompt
from task.flow.loader import flow_list
from task.flow.models import FlowList
from langchain_core.output_parsers import JsonOutputParser
from infrastructure.llm_client import llm


class Planner:
    """意图分析器
    生成 Command
    """
    async def predict_commands(
        self,
        dialogue_state: DialogueState,
        flow_list: FlowList,
        intents: dict[str, KnowledgeIntent]
    ) -> TurnPlan:
        # TODO 1. 加载 jinja2 模板 构建 提示词
        prompt_template, input_json = self._generate_prompt(dialogue_state, flow_list, intents)
        # TODO 2. 调用 LLM
        commands = await self._call_llm(prompt_template, input_json)
        return commands

    def _generate_prompt(
        self,
        dialogue_state: DialogueState,
        flow_list: FlowList,
        intents: dict[str, KnowledgeIntent]
    ):
        # TODO 1. 构建 7 个 json
        input_json = self._build_json_data(dialogue_state, flow_list, intents)
        # TODO 2. 加载 jinja2 模板 构建 提示词
        turn_plan_prompt = load_prompt("turn_plan")
        prompt_template = PromptTemplate.from_template(
            template=turn_plan_prompt,
            template_format="jinja2"
        )
        result = prompt_template.format(**input_json)
        # TODO 3. 返回 提示词
        return prompt_template, input_json

    def _build_json_data(
        self,
        dialogue_state: DialogueState,
        flow_list: FlowList,
        intents: dict[str, KnowledgeIntent]
    ) -> dict[str, Any]:
        # 1. 用户消息
        # TODO 改成历史消息拼接
        user_msg = HistoryBuilder.render_user_message(dialogue_state.pending_turn.user_message)
        #2. 历史对话
        current_conversation = HistoryBuilder.build(dialogue_state.get_current_session().turns)
        #3. 当前激活的任务
        active_task_json = dialogue_state.active_task.model_dump_json() if dialogue_state.active_task else None
        #4. 中断的任务
        suspended_tasks_json = json.dumps(
            [task.model_dump() for task in dialogue_state.paused_tasks],
            ensure_ascii=False
        )
        #5. 聚焦的业务对象
        focused_object_json = dialogue_state.focused_object.model_dump_json() if dialogue_state.focused_object else None
        #6. 流程清单
        available_flows_json = flow_list.model_dump_json()
        #7. 意图清单
        knowledge_intents_json = json.dumps([{
            "id": intent.id,
            "description": intent.description,
        } for intent in intents.values()], ensure_ascii=False)
        
        return {
            "user_message": user_msg,
            "current_conversation": current_conversation,
            "active_task_json": active_task_json,
            "interrupted_tasks_json": suspended_tasks_json,
            "focused_object_json": focused_object_json,
            "available_flows_json": available_flows_json,
            "knowledge_intents_json": knowledge_intents_json,
        }
    
    async def _call_llm(
        self,
        prompt_template: PromptTemplate,
        input_json: dict[str, Any]
    ) -> TurnPlan:
        chain = prompt_template | llm | JsonOutputParser()
        commands_result_dict = await chain.ainvoke(input_json)
        # TODO
        # commands_result_dict = {
        #     "task": {
        #         "commands": [
        #             {
        #                 "command": "start_flow",
        #                 "flow": "onboarding"
        #             }
        #         ]
        #     },
        #     "knowledge": None,
        #     "chitchat": None
        # }
        return TurnPlan.model_validate(commands_result_dict)


if __name__ == "__main__":
    async def main():
        planner = Planner()
        turn_plan = await planner.predict_commands(mock_dialogue_state, flow_list, KNOWLEDGE_INTENTS)
        print(turn_plan)

    asyncio.run(main())
