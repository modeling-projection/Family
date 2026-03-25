"""
Short-term Memory - Redis based
"""
import json
from typing import Optional, List, Dict, Any
from uuid import UUID
import redis.asyncio as redis


class ShortTermMemory:
    """短期记忆 - 基于 Redis"""

    def __init__(self, redis_client: redis.Redis, family_id: UUID):
        self.redis = redis_client
        self.family_id = family_id
        self.key_prefix = f"family:{family_id}:memory:short_term"

    async def add_interaction(self, interaction: Dict[str, Any], ttl: int = 3600):
        """添加短期交互记忆"""
        key = f"{self.key_prefix}:interactions"
        await self.redis.lpush(key, json.dumps(interaction))
        await self.redis.expire(key, ttl)

    async def get_recent_interactions(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取最近的交互"""
        key = f"{self.key_prefix}:interactions"
        interactions = await self.redis.lrange(key, 0, limit - 1)
        return [json.loads(i) for i in interactions]

    async def add_context(self, context_key: str, context_value: Any, ttl: int = 1800):
        """添加上下文"""
        key = f"{self.key_prefix}:context:{context_key}"
        await self.redis.set(key, json.dumps(context_value), ex=ttl)

    async def get_context(self, context_key: str) -> Optional[Any]:
        """获取上下文"""
        key = f"{self.key_prefix}:context:{context_key}"
        value = await self.redis.get(key)
        return json.loads(value) if value else None

    async def clear(self):
        """清除短期记忆"""
        keys = await self.redis.keys(f"{self.key_prefix}:*")
        if keys:
            await self.redis.delete(*keys)


class ConversationBuffer:
    """对话缓存 - 用于维持多轮对话连贯性"""

    def __init__(self, redis_client: redis.Redis, session_id: str):
        self.redis = redis_client
        self.session_id = session_id
        self.key = f"conversation:{session_id}"

    async def add_message(self, role: str, content: str, speaker: str = None):
        """添加消息"""
        message = {
            "role": role,
            "content": content,
            "speaker": speaker
        }
        await self.redis.rpush(self.key, json.dumps(message))
        await self.redis.expire(self.key, 1800)  # 30分钟过期

    async def get_messages(self, limit: int = 20) -> List[Dict[str, Any]]:
        """获取消息历史"""
        messages = await self.redis.lrange(self.key, -limit, -1)
        return [json.loads(m) for m in messages]

    async def clear(self):
        """清除对话"""
        await self.redis.delete(self.key)
