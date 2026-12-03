"""
Redis cache wrapper for workers.

Provides get/set operations with hit/miss tracking so we can
demonstrate that repeated searches benefit from caching.
"""

import json
import os
import redis


class Cache:
    """Simple Redis cache wrapper with hit/miss counters."""

    def __init__(self):
        self.client = redis.Redis(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=int(os.getenv("REDIS_PORT", 6379)),
            decode_responses=True,
        )
        self.hits = 0
        self.misses = 0

    def get(self, key):
        """Get a value from cache. Returns None on miss."""
        value = self.client.get(key)
        if value is not None:
            self.hits += 1
            return json.loads(value)
        self.misses += 1
        return None

    def set(self, key, value, ttl=300):
        """Store a value in cache with a TTL (default 5 minutes)."""
        self.client.setex(key, ttl, json.dumps(value))

    def get_stats(self):
        """Return hit/miss counts and hit rate."""
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total > 0 else 0
        return {"hits": self.hits, "misses": self.misses, "hit_rate": round(hit_rate, 2)}

    def make_key(self, prefix, *args):
        """Create a cache key from a prefix and arguments."""
        return f"{prefix}:{':'.join(str(a) for a in args)}"
