"""
Test suite for Family Simulation AI
"""
import pytest
from uuid import uuid4
from app.domain.family.entities import Family, Parent, Child
from app.domain.family.value_objects import (
    ParentPersonality, ChildPersonality, ChildState,
    ParentingStyle, PersonalityType, AgeGroup
)
from app.agents.base import DialogueContext, Message
from app.agents.director import DirectorAgent, EventTrigger
from app.agents.evaluator import EvaluatorAgent, StateImpact, EvaluationResult
from app.services.branch_manager import BranchManager, TimeJumpManager, SimulationSnapshot


class TestFamilyEntities:
    """测试家庭实体"""

    def test_create_family(self):
        family = Family(
            name="测试家庭",
            father=Parent(name="爸爸", role="father"),
            mother=Parent(name="妈妈", role="mother"),
            children=[Child(name="孩子", age=5)]
        )

        assert family.name == "测试家庭"
        assert family.father.name == "爸爸"
        assert len(family.children) == 1

    def test_child_age_up(self):
        child = Child(name="孩子", age=5)
        assert child.age == 5

        child.age_up(1)
        assert child.age == 6


class TestChildState:
    """测试孩子状态"""

    def test_child_state_defaults(self):
        state = ChildState()
        assert state.self_esteem == 50
        assert state.security == 50

    def test_to_radar_data(self):
        state = ChildState(self_esteem=80, security=60)
        data = state.to_radar_data()
        assert data["self_esteem"] == 80


class TestDialogueContext:
    """测试对话上下文"""

    def test_add_message(self):
        context = DialogueContext()
        msg = context.add_message("user", "你好", "father")
        assert msg.role == "user"
        assert msg.content == "你好"

    def test_get_history(self):
        context = DialogueContext()
        context.add_message("user", "你好", "father")
        history = context.get_history()
        assert len(history) == 1


class TestDirectorAgent:
    """测试导演 Agent"""

    def test_select_event(self):
        family = Family(
            name="测试家庭",
            father=Parent(name="爸爸", role="father"),
            children=[Child(name="孩子", age=5)]
        )

        director = DirectorAgent(family)
        event = director.select_event()
        assert event is not None

    def test_should_continue(self):
        family = Family(name="测试", father=Parent(name="爸", role="father"), children=[Child(name="孩", age=5)])
        director = DirectorAgent(family)
        context = DialogueContext(max_turns=5)

        assert director.should_continue(context) == True
        context.current_turn = 5
        assert director.should_continue(context) == False


class TestEvaluatorAgent:
    """测试评估器 Agent"""

    def test_rule_based_evaluate(self):
        evaluator = EvaluatorAgent()
        context = DialogueContext()
        context.add_message("father", "你怎么这么笨！", "father")

        result = evaluator._rule_based_evaluate(context, uuid4())
        assert result.event_id is not None

    def test_apply_impact_to_child(self):
        child = Child(name="孩子", age=5)
        original = child.state.self_esteem

        impact = StateImpact(attribute="self_esteem", change=10, reason="测试")
        result = EvaluationResult(event_id=uuid4(), summary="测试", emotional_state="测试", impacts=[impact])
        result.apply_to_child(child)

        assert child.state.self_esteem == original + 10


class TestBranchManager:
    """测试分支管理器"""

    def test_create_snapshot(self):
        storage = {}
        manager = BranchManager(storage)

        family_id = uuid4()
        snapshot = manager.create_snapshot(
            family_id=family_id,
            simulation_time=12,
            family_data={"name": "测试"},
            agent_states={},
            event_history=[],
            commit_message="初始"
        )

        assert snapshot.simulation_time == 12

    def test_create_branch(self):
        storage = {}
        manager = BranchManager(storage)
        manager.create_branch("experiment")
        assert "experiment" in manager.branches


class TestTimeJumpManager:
    """测试时间跳跃管理器"""

    def test_should_trigger_event(self):
        assert TimeJumpManager.should_trigger_event(6) == "入园/入学适应"
        assert TimeJumpManager.should_trigger_event(5) is None

    def test_calculate_evolution(self):
        state = {"self_esteem": 50, "security": 50}
        new_state = TimeJumpManager.calculate_evolution(12, "authoritative", state)
        assert "self_esteem" in new_state


class TestParentingStyles:
    def test_enum(self):
        assert ParentingStyle.AUTHORITATIVE.value == "authoritative"


class TestPersonalityTypes:
    def test_enum(self):
        assert PersonalityType.CALM.value == "calm"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
