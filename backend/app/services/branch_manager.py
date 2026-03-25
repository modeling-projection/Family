"""
Snapshot & Branch Management - Git-like versioning for simulations
"""
import json
from typing import Optional, List, Dict, Any
from uuid import UUID, uuid4
from datetime import datetime
from pydantic import BaseModel, Field


class SimulationSnapshot(BaseModel):
    """模拟快照"""
    id: UUID = Field(default_factory=uuid4)
    family_id: UUID
    simulation_time: int
    family_data: str
    agent_states: str
    event_history: str
    created_at: datetime = Field(default_factory=datetime.now)
    parent_snapshot_id: Optional[UUID] = None
    branch_name: str = "main"
    commit_message: str = ""
    is_head: bool = True


class BranchManager:
    """分支管理器"""

    def __init__(self, storage: dict):
        self.storage = storage
        self.branches: Dict[str, List[UUID]] = {}
        self.head: Dict[str, str] = {}
        self.current_branch = "main"
        if "main" not in self.branches:
            self.branches["main"] = []

    def create_snapshot(
        self,
        family_id: UUID,
        simulation_time: int,
        family_data: dict,
        agent_states: dict,
        event_history: list,
        commit_message: str = "",
        branch_name: str = None
    ) -> SimulationSnapshot:
        branch_name = branch_name or self.current_branch

        if branch_name not in self.branches:
            self.branches[branch_name] = []
            self.head[branch_name] = self.head.get("main", "")

        parent_id = self.head.get(branch_name) or None

        snapshot = SimulationSnapshot(
            family_id=family_id,
            simulation_time=simulation_time,
            family_data=json.dumps(family_data, ensure_ascii=False),
            agent_states=json.dumps(agent_states, ensure_ascii=False),
            event_history=json.dumps(event_history, ensure_ascii=False),
            parent_snapshot_id=parent_id,
            branch_name=branch_name,
            commit_message=commit_message
        )

        self.storage[str(snapshot.id)] = snapshot
        self.branches[branch_name].append(snapshot.id)
        self.head[branch_name] = str(snapshot.id)

        if parent_id and parent_id in self.storage:
            self.storage[parent_id].is_head = False

        return snapshot

    def get_snapshot(self, snapshot_id: UUID) -> Optional[SimulationSnapshot]:
        return self.storage.get(str(snapshot_id))

    def get_head_snapshot(self, branch_name: str = None) -> Optional[SimulationSnapshot]:
        branch_name = branch_name or self.current_branch
        head_id = self.head.get(branch_name)
        return self.storage.get(head_id) if head_id else None

    def create_branch(self, new_branch_name: str, from_branch: str = None) -> str:
        from_branch = from_branch or self.current_branch
        head_id = self.head.get(from_branch)

        self.branches[new_branch_name] = [head_id] if head_id else []
        self.head[new_branch_name] = head_id or ""
        return new_branch_name

    def checkout(self, branch_name: str) -> bool:
        if branch_name in self.branches:
            self.current_branch = branch_name
            return True
        return False

    def list_branches(self) -> List[str]:
        return list(self.branches.keys())


class TimeJumpManager:
    """时间跳跃管理器"""

    MILESTONES = {
        6: "入园/入学适应",
        12: "一岁成长",
        24: "两岁叛逆期",
        36: "入园第一年",
        48: "幼儿园中班",
        72: "幼小衔接",
        96: "小学三年级",
        144: "小升初",
        216: "中考"
    }

    @classmethod
    def should_trigger_event(cls, current_month: int) -> Optional[str]:
        return cls.MILESTONES.get(current_month)

    @classmethod
    def get_next_milestone(cls, current_month: int) -> int:
        for milestone in sorted(cls.MILESTONES.keys()):
            if milestone > current_month:
                return milestone
        return -1

    @classmethod
    def calculate_evolution(cls, months: int, parenting_style: str, current_state: dict) -> dict:
        monthly_change = {
            "self_esteem": 0.5, "security": 0.3, "self_drive": 0.4,
            "rebellion": 0.2, "communication_willingness": -0.1,
            "academic_performance": 0.5, "social_skills": 0.4, "emotional_regulation": 0.3
        }

        style_modifiers = {
            "authoritative": {"self_esteem": 0.1, "self_drive": 0.1},
            "authoritarian": {"rebellion": 0.15, "self_drive": 0.1},
            "permissive": {"self_esteem": 0.1, "self_drive": -0.1},
            "neglectful": {"security": -0.2, "self_drive": -0.1}
        }

        if parenting_style in style_modifiers:
            for attr, mod in style_modifiers[parenting_style].items():
                monthly_change[attr] = monthly_change.get(attr, 0) + mod

        new_state = current_state.copy()
        for attr, rate in monthly_change.items():
            if attr in new_state:
                new_state[attr] = max(0, min(100, new_state[attr] + rate * months / 12))

        return new_state
