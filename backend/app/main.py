"""
Family Simulation API - Main Entry
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID, uuid4

from app.domain.family.entities import Family, Parent, Child
from app.domain.family.value_objects import (
    ParentPersonality, ChildPersonality, ChildState,
    ParentingStyle, PersonalityType, AgeGroup
)
from app.services.simulation_engine import SimulationEngine, SimulationResult


app = FastAPI(
    title="Family Simulation API",
    description="家庭模拟系统 API",
    version="0.1.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage
families: dict[UUID, Family] = {}


# Request/Response Models
class CreateFamilyRequest(BaseModel):
    name: str
    father_name: str
    mother_name: str
    child_name: str
    child_age: int = 0
    parenting_style: str = "authoritative"


class SimulationRequest(BaseModel):
    family_id: UUID
    event: Optional[str] = None
    parent_role: str = "father"
    parent_action: Optional[str] = None


class FamilyResponse(BaseModel):
    id: UUID
    name: str
    father_name: Optional[str]
    mother_name: Optional[str]
    child_name: Optional[str]
    child_age: int
    child_state: dict


@app.get("/")
async def root():
    return {"message": "Family Simulation API", "version": "0.1.0"}


@app.post("/families", response_model=FamilyResponse)
async def create_family(request: CreateFamilyRequest):
    """创建家庭"""
    family_id = uuid4()

    father = Parent(
        name=request.father_name,
        role="father",
        parenting_style=ParentingStyle(request.parenting_style)
    )
    mother = Parent(
        name=request.mother_name,
        role="mother",
        parenting_style=ParentingStyle(request.parenting_style)
    )
    child = Child(
        name=request.child_name,
        age=request.child_age
    )

    family = Family(
        id=family_id,
        name=request.name,
        father=father,
        mother=mother,
        children=[child]
    )

    families[family_id] = family

    return FamilyResponse(
        id=family.id,
        name=family.name,
        father_name=father.name,
        mother_name=mother.name,
        child_name=child.name,
        child_age=child.age,
        child_state=child.state.to_radar_data()
    )


@app.get("/families/{family_id}", response_model=FamilyResponse)
async def get_family(family_id: UUID):
    """获取家庭信息"""
    if family_id not in families:
        raise HTTPException(status_code=404, detail="Family not found")

    family = families[family_id]
    child = family.get_primary_child()

    return FamilyResponse(
        id=family.id,
        name=family.name,
        father_name=family.father.name if family.father else None,
        mother_name=family.mother.name if family.mother else None,
        child_name=child.name if child else None,
        child_age=child.age if child else 0,
        child_state=child.state.to_radar_data() if child else {}
    )


@app.post("/simulation/run")
async def run_simulation(request: SimulationRequest):
    """运行模拟"""
    if request.family_id not in families:
        raise HTTPException(status_code=404, detail="Family not found")

    family = families[request.family_id]
    engine = SimulationEngine(family)

    result = await engine.run_event(
        force_event=request.event,
        parent_role=request.parent_role,
        parent_action=request.parent_action
    )

    return {
        "event": {
            "id": str(result.event.id),
            "title": result.event.title,
            "description": result.event.description
        },
        "dialogue": [
            {"speaker": m.speaker, "content": m.content}
            for m in result.dialogue.messages
        ],
        "evaluation": {
            "summary": result.evaluation.summary,
            "emotional_state": result.evaluation.emotional_state,
            "impacts": [
                {"attribute": i.attribute, "change": i.change, "reason": i.reason}
                for i in result.evaluation.impacts
            ]
        },
        "child_state": result.final_child_state
    }


@app.post("/simulation/time-jump/{family_id}")
async def time_jump(family_id: UUID, months: int = 6):
    """时间跳跃"""
    if family_id not in families:
        raise HTTPException(status_code=404, detail="Family not found")

    family = families[family_id]
    engine = SimulationEngine(family)
    result = await engine.run_time_jump(months)

    return result


@app.get("/health")
async def health():
    return {"status": "ok"}
