from fastapi import FastAPI
from app.database import Base, engine
from app.routers import posts

# Create all tables on startup (if they don't exist)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Social Network API",
    description="Optimised Posts API with Pagination + Redis Cache",
    version="1.0.0"
)

app.include_router(posts.router)


@app.get("/")
def root():
    return {
        "message": "Social Network API is running",
        "docs": "Visit /docs for interactive API documentation"
    }
