"""
Seed Script — Inserts 100,000 fake posts into SQLite for performance testing.

Usage:
    python seed.py

Note:
    Run this ONCE before starting the API server.
    Safe to re-run — it appends, not replaces.
"""

from app.database import SessionLocal, engine
from app.models import Post, Base
from faker import Faker

fake = Faker()

# Ensure tables exist
Base.metadata.create_all(bind=engine)

TOTAL_RECORDS = 100_000
BATCH_SIZE    = 1_000


def seed():
    db = SessionLocal()
    print(f"Seeding {TOTAL_RECORDS:,} posts in batches of {BATCH_SIZE}...")

    batch = []
    for i in range(1, TOTAL_RECORDS + 1):
        batch.append(Post(
            post_by      = fake.user_name(),
            post_dt      = fake.date_time_between(start_date="-2y", end_date="now"),
            post_details = fake.sentence(nb_words=20)
        ))

        if len(batch) == BATCH_SIZE:
            db.bulk_save_objects(batch)
            db.commit()
            batch = []
            print(f"  ✔ Inserted {i:,} rows...")

    # Insert any remaining rows
    if batch:
        db.bulk_save_objects(batch)
        db.commit()

    db.close()
    print("\n✅ Seeding complete!")


if __name__ == "__main__":
    seed()
