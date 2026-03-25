"""
Family Domain - Value Objects
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class ParentingStyle(str, Enum):
    """教育风格"""
    AUTHORITARIAN = "authoritarian"      # 专制型
    AUTHORITATIVE = "authoritative"      # 权威型
    PERMISSIVE = "permissive"            # 溺爱型
    NEGLECTFUL = "neglectful"            # 忽视型


class PersonalityType(str, Enum):
    """性格类型"""
    EXTROVERTED = "extroverted"          # 外向型
    INTROVERTED = "introverted"          # 内向型
    SENSITIVE = "sensitive"               # 敏感型
    CALM = "calm"                         # 冷静型


class AgeGroup(str, Enum):
    """年龄段"""
    INFANT = "infant"          # 0-3岁
    PRESCHOOL = "preschool"    # 3-6岁
    CHILDHOOD = "childhood"    # 6-12岁
    ADOLESCENCE = "adolescence" # 12-18岁


class ParentPersonality(BaseModel):
    """父母性格模型"""
    communication_style: str = "open"  # open, reserved, direct
    emotional_stability: float = Field(default=0.7, ge=0, le=1)  # 情绪稳定度
    patience_level: float = Field(default=0.6, ge=0, le=1)  # 耐心程度
    strictness: float = Field(default=0.5, ge=0, le=1)  # 严格程度
    warmth: float = Field(default=0.7, ge=0, le=1)  # 温暖程度


class ChildPersonality(BaseModel):
    """孩子性格模型"""
    temperament: PersonalityType = PersonalityType.CALM
    sensitivity: float = Field(default=0.5, ge=0, le=1)  # 敏感度
    sociability: float = Field(default=0.5, ge=0, le=1)  # 社交性
    adaptability: float = Field(default=0.5, ge=0, le=1)  # 适应性


class ChildState(BaseModel):
    """孩子状态数值面板"""
    age: int = 0
    age_group: AgeGroup = AgeGroup.INFANT

    # 核心发展指标 (0-100)
    self_esteem: float = Field(default=50, ge=0, le=100)      # 自尊心
    security: float = Field(default=50, ge=0, le=100)          # 安全感
    self_drive: float = Field(default=50, ge=0, le=100)        # 自驱力
    rebellion: float = Field(default=10, ge=0, le=100)         # 叛逆度
    communication_willingness: float = Field(default=70, ge=0, le=100)  # 沟通意愿
    academic_performance: float = Field(default=50, ge=0, le=100)  # 学业表现
    social_skills: float = Field(default=50, ge=0, le=100)     # 社交能力
    emotional_regulation: float = Field(default=50, ge=0, le=100)  # 情绪调节能力

    def to_radar_data(self) -> dict:
        """转换为雷达图数据"""
        return {
            "self_esteem": self.self_esteem,
            "security": self.security,
            "self_drive": self.self_drive,
            "rebellion": self.rebellion,
            "communication": self.communication_willingness,
            "academic": self.academic_performance,
            "social": self.social_skills,
            "emotional": self.emotional_regulation,
        }
