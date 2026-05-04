# Social Network API — Optimised Posts Endpoint

Solves the **API timeout problem** for a large Posts dataset using:
- ✅ **Pagination** — fetch data in chunks, never all at once
- ✅ **Redis Caching** — serve repeated requests from memory
- ✅ **DB Indexing** — fast queries via composite index on `post_dt` + `post_by`

---

## Tech Stack

| Layer        | Tech                    |
|--------------|-------------------------|
| Language     | Python 3.11+            |
| API Framework| FastAPI                 |
| Database     | SQLite (via SQLAlchemy) |
| Caching      | Redis                   |
| Dev Server   | Uvicorn                 |

---

## Project Structure

```
social_api/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app entry point
│   ├── database.py      # DB engine & session
│   ├── models.py        # ORM model (Posts table)
│   ├── schemas.py       # Pydantic request/response shapes
│   ├── crud.py          # Paginated DB query logic
│   ├── cache.py         # Redis cache helpers
│   └── routers/
│       ├── __init__.py
│       └── posts.py     # GET /getPostsUploaded route
├── seed.py              # Insert 100k fake posts for testing
├── requirements.txt
└── README.md
```

---

## Setup & Run

### 1. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Seed the Database (100k rows)
```bash
python seed.py
```

### 4. Start Redis (via Docker)
```bash
docker run -d -p 6379:6379 redis
```
> If you don't have Docker, install Redis locally: https://redis.io/docs/getting-started/

### 5. Run the API Server
```bash
uvicorn app.main:app --reload --port 8080
```

### 6. Open Interactive API Docs
```
http://localhost:8080/docs
```

---

## API Usage

### `GET /getPostsUploaded`

| Param       | Type | Default | Max | Description          |
|-------------|------|---------|-----|----------------------|
| `page`      | int  | 1       | —   | Page number          |
| `page_size` | int  | 20      | 100 | Posts per page       |

**Example Request:**
```
GET http://localhost:8080/getPostsUploaded?page=1&page_size=20
```

**Example Response:**
```json
{
  "total": 100000,
  "page": 1,
  "page_size": 20,
  "total_pages": 5000,
  "cache_hit": false,
  "data": [
    {
      "id": 1,
      "post_by": "john_doe",
      "post_dt": "2024-03-15T10:30:00",
      "post_details": "This is a sample post about something interesting."
    }
  ]
}
```

---

## Key Design Decisions

| Challenge              | Solution                                      |
|------------------------|-----------------------------------------------|
| Huge dataset timeout   | Pagination with `LIMIT` + `OFFSET`            |
| Repeated slow queries  | Redis cache with 60s TTL                      |
| Slow full table scans  | Composite index on `post_dt` + `post_by`      |
| Redis goes down        | Graceful fallback — still serves from DB      |
| Page out of range      | Returns empty `data: []` with correct metadata|

---

## Edge Cases Handled
- Redis down → gracefully falls back to DB (no crash)
- Page number beyond total pages → returns empty data with correct metadata
- `page_size` capped at 100 to prevent client abuse
- Cache TTL of 60s prevents stale data buildup
