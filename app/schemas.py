from pydantic import BaseModel
from datetime import datetime


# Shape of a single Post in API response
class PostResponse(BaseModel):
    id: int
    post_by: str
    post_dt: datetime
    post_details: str

    class Config:
        from_attributes = True  # Allows ORM model -> Pydantic conversion


# Paginated wrapper returned by the API
class PaginatedPostsResponse(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int
    data: list[PostResponse]
