import redis
import json

# Connect to local Redis instance
redis_client = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)

CACHE_TTL = 60  # Cache expires after 60 seconds


def build_cache_key(page: int, page_size: int) -> str:
    """Unique cache key per page+size combination"""
    return f"posts:page:{page}:size:{page_size}"


def get_cached_posts(page: int, page_size: int):
    """
    Return cached result if it exists, else None.
    Falls back gracefully if Redis is unavailable.
    """
    try:
        key = build_cache_key(page, page_size)
        cached = redis_client.get(key)
        if cached:
            return json.loads(cached)
        return None
    except Exception as e:
        print(f"[Cache WARN] Redis unavailable, skipping cache read: {e}")
        return None


def set_cached_posts(page: int, page_size: int, data: dict):
    """
    Store result in Redis with TTL.
    Falls back gracefully if Redis is unavailable.
    """
    try:
        key = build_cache_key(page, page_size)
        redis_client.setex(key, CACHE_TTL, json.dumps(data, default=str))
    except Exception as e:
        print(f"[Cache WARN] Redis unavailable, skipping cache write: {e}")


def invalidate_posts_cache():
    """
    Call this when new posts are added — wipe all post cache keys.
    Falls back gracefully if Redis is unavailable.
    """
    try:
        for key in redis_client.scan_iter("posts:*"):
            redis_client.delete(key)
    except Exception as e:
        print(f"[Cache WARN] Redis unavailable, skipping cache invalidation: {e}")
