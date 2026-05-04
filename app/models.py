from sqlalchemy import Column, Integer, String, DateTime, Index
from app.database import Base
import datetime


class Post(Base):
    __tablename__ = "posts"

    id           = Column(Integer, primary_key=True, index=True)
    post_by      = Column(String, nullable=False)
    post_dt      = Column(DateTime, default=datetime.datetime.utcnow)
    post_details = Column(String, nullable=False)

    # Composite index to speed up queries sorted/filtered by date
    __table_args__ = (
        Index("idx_post_dt_post_by", "post_dt", "post_by"),
    )
