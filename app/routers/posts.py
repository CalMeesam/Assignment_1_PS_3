import math
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.crud import get_posts_paginated
from app.cache import get_cached_posts, set_cached_posts
from app.schemas import PaginatedPostsResponse

router = APIRouter()


@router.get("/getPostsUploaded", response_model=PaginatedPostsResponse)
def getPostsUploaded(
    page: int      = Query(default=1,  ge=1,            description="Page number (starts at 1)"),
    page_size: int = Query(default=20, ge=1,   le=100,  description="Posts per page (max 100)"),
    db: Session    = Depends(get_db)
):
    """
    Returns paginated posts.

    Flow:
      1. Check Redis cache (fast path) — return instantly if hit.
      2. Query SQLite DB (slow path) — if cache miss.
      3. Store DB result in Redis for subsequent requests.

    Query Params:
      - page      : Which page to fetch (default=1)
      - page_size : How many posts per page (default=20, max=100)
    """

    # ── FAST PATH: Cache Hit ──────────────────────────────────────
    cached = get_cached_posts(page, page_size)
    if cached:
        cached["cache_hit"] = True
        return cached

    # ── SLOW PATH: DB Query ───────────────────────────────────────
    total, posts = get_posts_paginated(db, page, page_size)

    # Handle page beyond range — return empty gracefully
    if not posts and page > 1:
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": math.ceil(total / page_size) if total else 0,
            "data": [],
            "cache_hit": False
        }

    response = {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": math.ceil(total / page_size),
        "data": [
            {
                "id": p.id,
                "post_by": p.post_by,
                "post_dt": p.post_dt.isoformat(),
                "post_details": p.post_details,
            }
            for p in posts
        ],
        "cache_hit": False
    }

    # Store in cache for next request
    set_cached_posts(page, page_size, response)

    return response
