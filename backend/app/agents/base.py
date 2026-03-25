"""
Base Agent - All agents inherit from this
"""
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from uuid import UUID, uuid4


class AgentConfig(BaseModel):
    """Agent 配置"""
    name: str
    role: str
    system_prompt: str
    model: str = "gpt-4o"
    temperature: float = 0.7
    max_tokens: int = 2000


class Message(BaseModel):
    """对话消息"""
    id: UUID = Field(default_factory=uuid4)
    role: str  # system, user, assistant
    content: str
    timestamp: float  # Unix timestamp

    # 元数据
    speaker: Optional[str] = None  # father, mother, child
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DialogueContext(BaseModel):
    """对话上下文"""
    messages: List[Message] = Field(default_factory=list)
    current_turn: int = 0
    max_turns: int = 5

    def add_message(self, role: str, content: str, speaker: Optional[str] = None):
        """添加消息"""
        import time
        msg = Message(
            role=role,
            content=content,
            timestamp=time.time(),
            speaker=speaker
        )
        self.messages.append(msg)
        return msg

    def get_history(self) -> List[dict]:
        """获取对话历史"""
        return [
            {"role": m.role, "content": m.content}
            for m in self.messages
        ]


class BaseAgent(ABC):
    """Agent 基类"""

    def __init__(self, config: AgentConfig, llm_client=None):
        self.config = config
        self.llm_client = llm_client
        self.conversation_history: List[Message] = []

    @abstractmethod
    async def think(self, context: DialogueContext) -> str:
        """思考 - 生成回复"""
        pass

    @abstractmethod
    def build_system_prompt(self, context: Dict[str, Any]) -> str:
        """构建系统提示词"""
        pass

    async def respond(self, user_input: str, context: DialogueContext) -> str:
        """响应用户输入"""
        # 添加用户消息
        context.add_message("user", user_input, self.config.role)

        # 生成回复
        response = await self.think(context)

        # 添加助手消息
        context.add_message("assistant", response, self.config.role)

        return response

    def get_memory_prompt(self) -> str:
        """获取记忆提示词片段"""
        return ""
