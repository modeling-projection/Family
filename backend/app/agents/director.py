"""
Director Agent - 导演/协调器 Agent
"""
from typing import List, Dict, Any, Optional
from enum import Enum
from pydantic import BaseModel, Field
from uuid import UUID, uuid4

from app.agents.base import DialogueContext
from app.domain.family.entities import Family, Child, SimulationEvent


class EventTrigger(str, Enum):
    """事件触发类型"""
    MILESTONE = "milestone"          # 里程碑事件
    DAILY = "daily"                  # 日常生活事件
    CONFLICT = "conflict"             # 冲突事件
    ACHIEVEMENT = "achievement"      # 成就事件


class EventTemplate(BaseModel):
    """事件模板"""
    id: UUID = Field(default_factory=uuid4)
    title: str
    description: str
    trigger_type: EventTrigger
    age_range: tuple = (0, 18)  # 适用年龄范围
    conditions: Dict[str, Any] = Field(default_factory=dict)  # 触发条件
    severity: int = 5  # 1-10
    participants: List[str] = Field(default_factory=list)  # 预期参与者


# 内置事件模板库
DEFAULT_EVENT_TEMPLATES = [
    EventTemplate(
        title="上幼儿园第一天",
        description="孩子第一次上幼儿园，面对分离焦虑",
        trigger_type=EventTrigger.MILESTONE,
        age_range=(3, 4),
        severity=7,
        participants=["father", "mother", "child"]
    ),
    EventTemplate(
        title="考试没考好",
        description="孩子考试成绩不理想",
        trigger_type=EventTrigger.CONFLICT,
        age_range=(6, 18),
        conditions={"academic_threshold": 60},
        severity=6,
        participants=["father", "child"]
    ),
    EventTemplate(
        title="和小朋友吵架",
        description="孩子和同学发生争执",
        trigger_type=EventTrigger.CONFLICT,
        age_range=(4, 18),
        severity=4,
        participants=["child"]
    ),
    EventTemplate(
        title="获得表扬",
        description="孩子做了好事或学习进步",
        trigger_type=EventTrigger.ACHIEVEMENT,
        age_range=(3, 18),
        severity=5,
        participants=["father", "mother", "child"]
    ),
    EventTemplate(
        title="想要买玩具",
        description="孩子吵闹要买玩具",
        trigger_type=EventTrigger.DAILY,
        age_range=(3, 12),
        severity=3,
        participants=["father", "mother", "child"]
    ),
]


class DirectorAgent:
    """导演 Agent - 负责事件分发和流程控制"""

    def __init__(self, family: Family, event_templates: List[EventTemplate] = None):
        self.family = family
        self.event_templates = event_templates or DEFAULT_EVENT_TEMPLATES
        self.current_event: Optional[SimulationEvent] = None
        self.event_history: List[SimulationEvent] = []

    def select_event(self, force_event: str = None) -> Optional[SimulationEvent]:
        """选择下一个事件"""
        child = self.family.get_primary_child()
        if not child:
            return None

        # 如果指定了特定事件
        if force_event:
            template = next(
                (t for t in self.event_templates if t.title == force_event),
                None
            )
            if template:
                return self._create_event(template, child)

        # 根据年龄和状态选择事件
        eligible_events = [
            t for t in self.event_templates
            if t.age_range[0] <= child.age <= t.age_range[1]
        ]

        if not eligible_events:
            # 默认日常事件
            return self._create_event(
                EventTemplate(
                    title="日常对话",
                    description="家庭日常互动",
                    trigger_type=EventTrigger.DAILY,
                    age_range=(0, 18),
                    severity=3
                ),
                child
            )

        # 随机选择（实际实现中可以加入权重）
        import random
        template = random.choice(eligible_events)
        return self._create_event(template, child)

    def _create_event(self, template: EventTemplate, child: Child) -> SimulationEvent:
        """从模板创建事件"""
        event = SimulationEvent(
            family_id=self.family.id,
            title=template.title,
            description=template.description,
            trigger_conditions=template.conditions,
            simulated_month=self.family.current_time,
            event_type=template.trigger_type.value,
            severity=template.severity,
            participants=template.participants
        )
        self.current_event = event
        return event

    def should_continue(self, dialogue_context: DialogueContext) -> bool:
        """判断是否继续对话"""
        # 达到最大回合数
        if dialogue_context.current_turn >= dialogue_context.max_turns:
            return False

        # 事件已标记为结束
        if self.current_event and self.current_event.resolved:
            return False

        return True

    def advance_turn(self, dialogue_context: DialogueContext):
        """推进回合"""
        dialogue_context.current_turn += 1

    def resolve_event(self, outcome: str):
        """标记事件为已解决"""
        if self.current_event:
            self.current_event.resolved = True
            self.current_event.outcome_summary = outcome
            self.event_history.append(self.current_event)
