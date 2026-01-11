import logging
from typing import Dict, Union

import redis

from app.core.config import settings

logger = logging.getLogger(__name__)


class RedisClient:
    def __init__(self):
        self.redis = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
        )

    def get(self, key):
        value = self.redis.get(key)
        if value:
            return value.decode("utf-8")
        return None

    def get_many(self, keys):
        return self.redis.mget(keys)

    def set(self, key, value, ex):
        return self.redis.set(key, value, ex=ex)

    def delete(self, key):
        return self.redis.delete(key)

    def delete_many(self, keys):
        return self.redis.delete(*keys)


redis_client = RedisClient()


class CacheClient:
    def __init__(
        self,
        prefix: str,
        exp: int,
        using_hash_tag: bool = False,
    ):
        self.exp = exp
        self.prefix = prefix if not using_hash_tag else f"{{{prefix}}}"

    def get(
        self,
        unique_key: str,
    ):
        return redis_client.get(f"{self.prefix}:{unique_key}")

    def get_many(
        self,
        unique_keys: list,
    ) -> Dict[Union[str, int], Union[str, dict, int]]:
        keys = [f"{self.prefix}:{unique_key}" for unique_key in unique_keys]
        values = redis_client.get_many(keys)
        return {
            unique_key: value.decode("utf-8") if value else None
            for unique_key, value in zip(unique_keys, values)
        }

    def set(
        self,
        unique_key: str,
        value: str,
    ):
        return redis_client.set(f"{self.prefix}:{unique_key}", value, ex=self.exp)

    def delete(
        self,
        unique_key: str,
    ):
        return redis_client.delete(f"{self.prefix}:{unique_key}")

    def delete_many(
        self,
        unique_keys: list,
    ):
        keys = [f"{self.prefix}:{unique_key}" for unique_key in unique_keys]
        return redis_client.delete_many(keys)

    def delete_all(self):
        for key in redis_client.redis.scan_iter(f"{self.prefix}*", count=1000):
            redis_client.delete(key)
