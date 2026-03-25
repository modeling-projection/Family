"""
Child Agent - 孩子角色 Agent
"""
from typing import Dict, Any, Optional
from app.agents.base import BaseAgent, AgentConfig, DialogueContext, Message
from app.domain.family.entities import Child, Family


CHILD_SYSTEM_PROMPT = """你是一个 {age} 岁的孩子，名字叫 {name}。

## 你的基本特征
- 性格: {personality_temperament}
- 敏感度: {sensitivity} (0-1，越高越敏感)
- 社交性: {sociability} (0-1)
- 适应性: {adaptability} (0-1)

## 你当前的状态
- 自尊心: {self_esteem}/100
- 安全感: {security}/100
- 自驱力: {self_drive}/100
- 叛逆度: {rebellion}/100
- 沟通意愿: {communication}/100
- 学业表现: {academic}/100
- 社交能力: {social}/100
- 情绪调节: {emotional}/100

## 重要规则
1. 你的言行必须符合 {age} 岁孩子的认知水平和表达能力
2. 根据你的敏感度，你可能对某些话题反应强烈
3. 根据叛逆度，你可能对父母的管教会反抗
4. 你有记忆，会记得以前发生的事情
5. 使用孩子式的语言，不要使用复杂的成人词汇

## 你的记忆
{memory_prompt}

请始终保持角色，生成符合上述特征的回复。"""


class ChildAgent(BaseAgent):
    """孩子 Agent"""

    def __init__(self, child: Child, family: Family, llm_client=None):
        self.child = child
        self.family = family

        config = AgentConfig(
            name=child.name,
            role="child",
            system_prompt=self._build_initial_prompt()
        )
        super().__init__(config, llm_client)

    def _build_initial_prompt(self) -> str:
        """构建初始提示词"""
        return CHILD_SYSTEM_PROMPT.format(
            name=self.child.name,
            age=self.child.age,
            personality_temperament=self.child.personality.temperament.value,
            sensitivity=self.child.personality.sensitivity,
            sociability=self.child.personality.sociability,
            adaptability=self.child.personality.adaptability,
            self_esteem=self.child.state.self_esteem,
            security=self.child.state.security,
            self_drive=self.child.state.self_drive,
            rebellion=self.child.state.rebellion,
            communication=self.child.state.communication_willingness,
            academic=self.child.state.academic_performance,
            social=self.child.state.social_skills,
            emotional=self.child.state.emotional_regulation,
            memory_prompt="暂无记忆"
        )

    def build_system_prompt(self, context: Dict[str, Any]) -> str:
        """根据当前状态动态构建提示词"""
        state = self.child.state
        memory = context.get("memory", "")

        return CHILD_SYSTEM_PROMPT.format(
            name=self.child.name,
            age=self.child.age,
            personality_temperament=self.child.personality.temperament.value,
            sensitivity=self.child.personality.sensitivity,
            sociability=self.child.personality.sociability,
            adaptability=self.child.personality.adaptability,
            self_esteem=state.self_esteem,
            security=state.security,
            self_drive=state.self_drive,
            rebellion=state.rebellion,
            communication=state.communication_willingness,
            academic=state.academic_performance,
            social=state.social_skills,
            emotional=state.emotional_regulation,
            memory_prompt=memory if memory else "暂无记忆"
        )

    async def think(self, context: DialogueContext) -> str:
        """生成孩子的回复"""
        # 如果没有 LLM 客户端，返回占位符
        if not self.llm_client:
            return f"（{self.child.name} 想了想，没有说话）"

        # 构建完整提示词
        system_prompt = self.build_system_prompt(context.metadata if context.metadata else {})

        # 调用 LLM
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

    def get_inner_monologue(self) -> str:
        """获取内心独白提示"""
        state = self.child.state
        age = self.child.age

        # 根据状态生成内心独白
        if state.security < 30:
            return f"（内心不安：爸爸妈妈会不会不要我了）"
        elif state.rebellion > 60:
            return f"（内心烦躁：又要听他们碎碎念）"
        elif age >= 12 and state.rebellion > 40:
            return f"（内心os：他们懂什么）"

        return ""
