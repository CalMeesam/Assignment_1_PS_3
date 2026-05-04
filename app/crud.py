from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Post


def get_posts_paginated(db: Session, page: int, page_size: int):
    """
    Fetch posts with pagination.
    - OFFSET skips rows already seen
    - LIMIT caps rows per request
    - ORDER BY post_dt ensures consistent ordering (uses our index)
    """
    offset = (page - 1) * page_size

    # Total count for frontend to know total pages
    total = db.query(func.count(Post.id)).scalar()

    posts = (
        db.query(Post)
        .order_by(Post.post_dt.desc())   # Latest posts first
        .offset(offset)
        .limit(page_size)
        .all()
    )

    return total, posts
