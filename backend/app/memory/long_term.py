"""
Long-term Memory - Vector Database based
"""
import json
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime


class EpisodicMemory:
    """长期情节记忆 - 基于向量数据库"""

    def __init__(self, chroma_client, family_id: UUID):
        self.chroma = chroma_client
        self.family_id = family_id
        self.collection_name = f"family_{family_id}_memories"

        # 获取或创建 collection
        self.collection = chroma_client.get_or_create_collection(
            name=self.collection_name,
            metadata={"family_id": str(family_id)}
        )

    def add_memory(
        self,
        memory_id: str,
        content: str,
        metadata: Dict[str, Any],
        embedding: List[float] = None
    ):
        """添加记忆"""
        self.collection.add(
            ids=[memory_id],
            documents=[content],
            metadatas=[{
                **metadata,
                "family_id": str(self.family_id),
                "created_at": datetime.now().isoformat()
            }],
            embeddings=[embedding] if embedding else None
        )

    def search_memories(
        self,
        query_embedding: List[float] = None,
        query_text: str = None,
        n_results: int = 5,
        filter_criteria: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """搜索记忆"""
        results = self.collection.query(
            query_embeddings=[query_embedding] if query_embedding else None,
            query_texts=[query_text] if query_text else None,
            n_results=n_results,
            where=filter_criteria
        )

        memories = []
        if results["ids"]:
            for i, memory_id in enumerate(results["ids"][0]):
                memories.append({
                    "id": memory_id,
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i] if "distances" in results else None
                })

        return memories

    def get_memories_by_time_range(
        self,
        start_time: str,
        end_time: str,
        n_results: int = 10
    ) -> List[Dict[str, Any]]:
        """按时间范围获取记忆"""
        return self.search_memories(
            filter_criteria={
                "created_at": {
                    "$gte": start_time,
                    "$lte": end_time
                }
            },
            n_results=n_results
        )

    def get_similar_emotional_memories(
        self,
        emotional_tag: str,
        n_results: int = 5
    ) -> List[Dict[str, Any]]:
        """获取相似情感记忆"""
        return self.search_memories(
            filter_criteria={"emotional_tag": emotional_tag},
            n_results=n_results
        )

    def delete_memory(self, memory_id: str):
        """删除记忆"""
        self.collection.delete(ids=[memory_id])

    def clear_family_memories(self):
        """清除家庭所有记忆"""
        self.collection.delete(where={"family_id": str(self.family_id)})


class MemoryImportanceAnalyzer:
    """记忆重要性分析器"""

    # 重要事件关键词
    IMPORTANT_KEYWORDS = [
        "第一次", "获奖", "生病", "受伤", "升学", "搬家",
        "分离", "死亡", "冲突", "和解", "表扬", "批评",
        "生日", "节日", "考试", "离家"
    ]

    @classmethod
    def analyze_importance(cls, event_title: str, event_description: str) -> float:
        """分析记忆重要性 (0-1)"""
        text = f"{event_title} {event_description}".lower()
        importance = 0.3  # 基础重要性

        for keyword in cls.IMPORTANT_KEYWORDS:
            if keyword in text:
                importance += 0.1

        return min(1.0, importance)

    @classmethod
    def extract_emotional_tags(cls, content: str) -> List[str]:
        """提取情感标签"""
        tags = []

        positive = ["开心", "高兴", "快乐", "表扬", "奖励", "拥抱", "爱"]
        negative = ["难过", "伤心", "生气", "害怕", "批评", "打骂", "失望"]
        neutral = ["日常", "普通", "正常"]

        for tag in positive:
            if tag in content:
                tags.append("positive")
                break

        for tag in negative:
            if tag in content:
                tags.append("negative")
                break

        for tag in neutral:
            if tag in content:
                tags.append("neutral")
                break

        return tags if tags else ["neutral"]
