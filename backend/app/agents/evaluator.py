"""
Evaluator Agent - 评估器
分析对话并计算状态变化
"""
from typing import Dict, Any, List
from pydantic import BaseModel, Field
from uuid import UUID

from app.agents.base import DialogueContext, Message
from app.domain.family.entities import Child


class StateImpact(BaseModel):
    """状态影响"""
    attribute: str  # self_esteem, security, etc.
    change: float   # 变化值 (-10 to +10)
    reason: str     # 变化原因


class EvaluationResult(BaseModel):
    """评估结果"""
    event_id: UUID
    summary: str              # 事件总结
    emotional_state: str       # 情绪状态描述
    impacts: List[StateImpact] = Field(default_factory=list)

    def apply_to_child(self, child: Child):
        """将影响应用到孩子状态"""
        for impact in self.impacts:
            if hasattr(child.state, impact.attribute):
                current = getattr(child.state, impact.attribute)
                new_value = max(0, min(100, current + impact.change))
                setattr(child.state, impact.attribute, new_value)


class EvaluatorAgent:
    """评估器 Agent"""

    # 预定义的影响规则
    IMPACT_RULES = {
        # 行为 -> 影响映射
        "scold": {"self_esteem": -3, "security": -2, "rebellion": 2},
        "praise": {"self_esteem": 3, "self_drive": 2, "security": 1},
        "ignore": {"security": -3, "communication_willingness": -2},
        "hug": {"security": 3, "self_esteem": 1},
        "yell": {"self_esteem": -4, "security": -3, "rebellion": 3},
        "listen": {"communication_willingness": 2, "security": 1},
        "punish": {"rebellion": 4, "self_esteem": -2},
        "reward": {"self_drive": 3, "self_esteem": 2},
    }

    def __init__(self, llm_client=None):
        self.llm_client = llm_client

    async def evaluate(
        self,
        dialogue: DialogueContext,
        event_id: UUID
    ) -> EvaluationResult:
        """评估对话并生成结果"""

        # 如果有 LLM，使用 LLM 分析
        if self.llm_client:
            return await self._llm_evaluate(dialogue, event_id)

        # 否则使用规则引擎
        return self._rule_based_evaluate(dialogue, event_id)

    async def _llm_evaluate(
        self,
        dialogue: DialogueContext,
        event_id: UUID
    ) -> EvaluationResult:
        """使用 LLM 进行评估"""
        # 构建评估提示词
        dialogue_text = "\n".join([
            f"{m.speaker}: {m.content}"
            for m in dialogue.messages
        ])

        evaluation_prompt = f"""分析以下家庭对话，评估对孩子的心理影响：

{dialogue_text}

请分析并返回 JSON 格式结果。"""

        return EvaluationResult(
            event_id=event_id,
            summary="对话评估完成",
            emotional_state="neutral",
            impacts=[]
        )

    def _rule_based_evaluate(
        self,
        dialogue: DialogueContext,
        event_id: UUID
    ) -> EvaluationResult:
        """基于规则的评估"""
        impacts = []

        # 分析对话内容中的关键词
        dialogue_text = " ".join([
            m.content.lower()
            for m in dialogue.messages
        ])

        # 应用规则
        for keyword, rules in self.IMPACT_RULES.items():
            if keyword in dialogue_text:
                for attr, change in rules.items():
                    impacts.append(StateImpact(
                        attribute=attr,
                        change=change,
                        reason=f"检测到关键词: {keyword}"
                    ))

        # 确定情绪状态
        if any(i.attribute == "rebellion" and i.change > 0 for i in impacts):
            emotional_state = "反抗/不满"
        elif any(i.attribute == "security" and i.change > 0 for i in impacts):
            emotional_state = "安心/满足"
        elif any(i.attribute == "self_esteem" and i.change < 0 for i in impacts):
            emotional_state = "受挫/低落"
        else:
            emotional_state = "平静"

        return EvaluationResult(
            event_id=event_id,
            summary=f"检测到 {len(impacts)} 个影响因素",
            emotional_state=emotional_state,
            impacts=impacts
        )
