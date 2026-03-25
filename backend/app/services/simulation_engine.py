"""
Simulation Engine - 模拟引擎核心
"""
from typing import Dict, Any, Optional, List
from uuid import UUID, uuid4
from pydantic import BaseModel

from app.domain.family.entities import Family, Child, SimulationEvent
from app.agents.base import DialogueContext
from app.agents.director import DirectorAgent
from app.agents.evaluator import EvaluatorAgent, EvaluationResult
from app.agents.characters.parent import ParentAgent
from app.agents.characters.child import ChildAgent


class SimulationResult(BaseModel):
    """模拟结果"""
    event: SimulationEvent
    dialogue: DialogueContext
    evaluation: EvaluationResult
    final_child_state: dict


class SimulationEngine:
    """模拟引擎 - 核心控制器"""

    def __init__(
        self,
        family: Family,
        director: Optional[DirectorAgent] = None,
        evaluator: Optional[EvaluatorAgent] = None,
        llm_client=None
    ):
        self.family = family
        self.director = director or DirectorAgent(family)
        self.evaluator = evaluator or EvaluatorAgent(llm_client)

        # 初始化 Agents
        child = family.get_primary_child()
        if child:
            self.child_agent = ChildAgent(child, family, llm_client)
            self.parent_agents: Dict[str, ParentAgent] = {}

            # 创建父母 Agents
            if family.father:
                self.parent_agents["father"] = ParentAgent(
                    family.father, family, child, llm_client
                )
            if family.mother:
                self.parent_agents["mother"] = ParentAgent(
                    family.mother, family, child, llm_client
                )
        else:
            self.child_agent = None
            self.parent_agents = {}

    async def run_event(
        self,
        force_event: str = None,
        parent_role: str = "father",
        parent_action: str = None
    ) -> SimulationResult:
        """运行单个事件"""
        # 1. 选择事件
        event = self.director.select_event(force_event)
        if not event:
            raise ValueError("无法创建事件")

        # 2. 创建对话上下文
        dialogue = DialogueContext(max_turns=5)

        # 添加事件描述
        dialogue.add_message(
            "system",
            f"【场景】{event.title}\n{event.description}",
            "system"
        )

        # 3. 执行对话回合
        await self._run_dialogue_loop(
            dialogue, event, parent_role, parent_action
        )

        # 4. 评估结果
        evaluation = await self.evaluator.evaluate(dialogue, event.id)

        # 5. 应用状态变化
        child = self.family.get_primary_child()
        if child:
            evaluation.apply_to_child(child)

        # 6. 标记事件结束
        self.director.resolve_event(evaluation.summary)

        return SimulationResult(
            event=event,
            dialogue=dialogue,
            evaluation=evaluation,
            final_child_state=child.state.to_radar_data() if child else {}
        )

    async def _run_dialogue_loop(
        self,
        dialogue: DialogueContext,
        event: SimulationEvent,
        parent_role: str,
        parent_action: Optional[str]
    ):
        """执行对话循环"""
        if not self.child_agent:
            return

        parent_agent = self.parent_agents.get(parent_role)
        if not parent_agent:
            return

        # 回合循环
        turn = 0
        while turn < dialogue.max_turns:
            # 父母先行动
            if turn == 0 and parent_action:
                parent_response = parent_action
            else:
                # 获取父母回复
                parent_response = await parent_agent.think(dialogue)

            # 添加父母消息
            dialogue.add_message(
                parent_agent.config.role,
                parent_response,
                parent_role
            )

            # 获取孩子回复
            child_response = await self.child_agent.think(dialogue)

            # 添加孩子消息
            dialogue.add_message(
                self.child_agent.config.role,
                child_response,
                "child"
            )

            turn += 1
            dialogue.current_turn = turn

            # 检查是否需要继续
            if not self.director.should_continue(dialogue):
                break

    async def run_time_jump(
        self,
        months: int = 6
    ) -> Dict[str, Any]:
        """时间跳跃 - 批量演化"""
        # 里程碑月份
        milestones = [6, 12, 24, 48, 72, 96, 144, 216]

        events_triggered = []

        for month in range(self.family.current_time + 1, self.family.current_time + months + 1):
            child = self.family.get_primary_child()
            if not child:
                break

            if month in milestones:
                result = await self.run_event()
                events_triggered.append({
                    "month": month,
                    "event": result.event.title,
                    "evaluation": result.evaluation.dict()
                })

        self.family.current_time += months

        return {
            "new_time": self.family.current_time,
            "events_triggered": events_triggered,
            "child_state": self.family.get_primary_child().state.to_radar_data()
        }

    def create_snapshot(self) -> str:
        """创建快照"""
        import json
        return json.dumps({
            "family": self.family.model_dump(),
            "current_time": self.family.current_time
        })
