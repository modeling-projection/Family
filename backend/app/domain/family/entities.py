"""
Family Domain - Entities
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID, uuid4
from datetime import datetime

from .value_objects import ParentPersonality, ChildPersonality, ChildState, ParentingStyle, AgeGroup


class Parent(BaseModel):
    """父母实体"""
    id: UUID = Field(default_factory=uuid4)
    role: str = "father"  # father, mother
    name: str
    personality: ParentPersonality = Field(default_factory=ParentPersonality)
    parenting_style: ParentingStyle = ParentingStyle.AUTHORITATIVE

    # 记忆配置
    memory_importance_threshold: float = 0.7
    max_short_term_memories: int = 10


class Child(BaseModel):
    """孩子实体"""
    id: UUID = Field(default_factory=uuid4)
    name: str
    age: int = 0
    personality: ChildPersonality = Field(default_factory=ChildPersonality)
    state: ChildState = Field(default_factory=ChildState)

    # 成长里程碑
    milestones: List[str] = Field(default_factory=list)

    def age_up(self, years: int = 1):
        """成长"""
        self.age += years
        self.state.age = self.age

        # 更新年龄段
        if self.age < 3:
            self.state.age_group = AgeGroup.INFANT
        elif self.age < 6:
            self.state.age_group = AgeGroup.PRESCHOOL
        elif self.age < 12:
            self.state.age_group = AgeGroup.CHILDHOOD
        else:
            self.state.age_group = AgeGroup.ADOLESCENCE


class Family(BaseModel):
    """家庭聚合根"""
    id: UUID = Field(default_factory=uuid4)
    name: str = "我的家庭"
    created_at: datetime = Field(default_factory=datetime.now)

    # 家庭成员
    father: Optional[Parent] = None
    mother: Optional[Parent] = None
    children: List[Child] = Field(default_factory=list)

    # 家庭配置
    income_level: str = "middle"  # low, middle, high
    education_emphasis: float = Field(default=0.7, ge=0, le=1)  # 教育重视程度
    communication_mode: str = "open"  # open, traditional

    # 模拟配置
    simulation_speed: str = "normal"  # fast, normal, realistic
    current_time: int = 0  # 模拟的月数

    def get_primary_child(self) -> Optional[Child]:
        """获取主要模拟的孩子"""
        return self.children[0] if self.children else None


class FamilySnapshot(BaseModel):
    """家庭快照 - 用于分支/回滚"""
    id: UUID = Field(default_factory=uuid4)
    family_id: UUID
    simulation_time: int  # 模拟的月数
    created_at: datetime = Field(default_factory=datetime.now)

    # 序列化状态
    family_data: str  # JSON serialized Family

    # 分支信息
    parent_snapshot_id: Optional[UUID] = None
    branch_name: str = "main"


class SimulationEvent(BaseModel):
    """模拟事件"""
    id: UUID = Field(default_factory=uuid4)
    family_id: UUID

    # 事件元数据
    title: str  # 事件标题
    description: str  # 事件描述
    trigger_conditions: dict  # 触发条件

    # 时间信息
    simulated_month: int  # 发生月份
    duration: int = 1  # 持续时间

    # 事件类型
    event_type: str  # daily, milestone, conflict, achievement
    severity: int = Field(default=5, ge=1, le=10)  # 严重程度

    # 参与者
    participants: List[str] = Field(default_factory=list)  # role ids

    # 事件结果
    resolved: bool = False
    outcome_summary: Optional[str] = None
