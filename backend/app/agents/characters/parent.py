"""
Parent Agent - 父母角色 Agent
"""
from typing import Dict, Any, Optional
from app.agents.base import BaseAgent, AgentConfig, DialogueContext
from app.domain.family.entities import Parent, Family, Child
from app.domain.family.value_objects import ParentingStyle


PARENT_SYSTEM_PROMPT = """你是 {name}，是这个家庭的{role}。

## 你的性格特征
- 沟通风格: {communication_style}
- 情绪稳定度: {emotional_stability} (0-1)
- 耐心程度: {patience_level} (0-1)
- 严格程度: {strictness} (0-1)
- 温暖程度: {warmth} (0-1)

## 你的教育风格
 parenting_style: {parenting_style}

## 你的孩子信息
孩子名字: {child_name}
孩子年龄: {child_age}岁

## 孩子当前状态（供参考）
{child_state_info}

## 重要规则
1. 根据你的教育风格来回应孩子
2. 你的言行必须符合你的性格设定
3. 严格程度高时，你会更强调规则和纪律
4. 温暖程度高时，你会更多表达关爱和支持
5. 情绪稳定度低时，你可能更容易发火

## 家庭背景
- 家庭收入水平: {income_level}
- 教育重视程度: {education_emphasis}

请根据以上设定，生成符合你角色特征的回复。"""


class ParentAgent(BaseAgent):
    """父母 Agent"""

    def __init__(self, parent: Parent, family: Family, child: Child, llm_client=None):
        self.parent = parent
        self.family = family
        self.child = child

        config = AgentConfig(
            name=parent.name,
            role=parent.role,
            system_prompt=self._build_initial_prompt()
        )
        super().__init__(config, llm_client)

    def _build_initial_prompt(self) -> str:
        """构建初始提示词"""
        state = self.child.state

        return PARENT_SYSTEM_PROMPT.format(
            name=self.parent.name,
            role="父亲" if self.parent.role == "father" else "母亲",
            communication_style=self.parent.personality.communication_style,
            emotional_stability=self.parent.personality.emotional_stability,
            patience_level=self.parent.personality.patience_level,
            strictness=self.parent.personality.strictness,
            warmth=self.parent.personality.warmth,
            parenting_style=self.parent.parenting_style.value,
            child_name=self.child.name,
            child_age=self.child.age,
            child_state_info=f"""
- 自尊心: {state.self_esteem}/100
- 安全感: {state.security}/100
- 叛逆度: {state.rebellion}/100
- 沟通意愿: {state.communication_willingness}/100
""",
            income_level=self.family.income_level,
            education_emphasis=self.family.education_emphasis
        )

    def build_system_prompt(self, context: Dict[str, Any]) -> str:
        """根据当前状态动态构建提示词"""
        return self._build_initial_prompt()

    async def think(self, context: DialogueContext) -> str:
        """生成父母的回复"""
        if not self.llm_client:
            actions = ["温和地询问", "轻声安慰", "严肃地教育", "拥抱孩子"]
            return f"（{self.parent.name} {actions[hash(context.messages[-1].content) % len(actions)]}）"

        system_prompt = self.build_system_prompt(context.metadata if context.metadata else {})

        response = await self.llm_client.chat.completions.create(
            model=self.config.model,
            messages=[
                {"role": "system", "content": system_prompt},
                *context.get_history()
            ],
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens
        )

        return response.choices[0].message.content
