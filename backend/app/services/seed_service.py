from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta, timezone
from random import randint


def seed_demo_data(db) -> None:
    if db.users.count_documents({}) == 0:
        db.users.insert_one({
            "email": "admin@shopalytics.local",
            "password_hash": generate_password_hash("ChangeMe123!"),
            "name": "Store Admin",
            "role": "admin",
        })

    if db.zones.count_documents({"store_id": "store_demo"}) == 0:
        db.zones.insert_many([
            {
                "store_id": "store_demo",
                "zone_id": "entrance",
                "name": "Entrance",
                "polygon": [[0.0, 0.0], [0.25, 0.0], [0.25, 0.25], [0.0, 0.25]],
            },
            {
                "store_id": "store_demo",
                "zone_id": "aisle_a",
                "name": "Aisle A",
                "polygon": [[0.25, 0.0], [0.65, 0.0], [0.65, 0.6], [0.25, 0.6]],
            },
            {
                "store_id": "store_demo",
                "zone_id": "checkout",
                "name": "Checkout",
                "polygon": [[0.65, 0.0], [1.0, 0.0], [1.0, 0.35], [0.65, 0.35]],
            },
        ])

    if db.metric_snapshots.count_documents({"store_id": "store_demo"}) == 0:
        now = datetime.now(timezone.utc)
        docs = []
        for i in range(60):
            ts = now - timedelta(minutes=60 - i)
            occupancy = 6 + (i % 8)
            docs.append({
                "store_id": "store_demo",
                "timestamp": ts,
                "occupancy": occupancy,
                "entries": 1 if i % 7 == 0 else 0,
                "zone_counts": {
                    "entrance": occupancy // 4,
                    "aisle_a": occupancy // 2,
                    "checkout": max(1, occupancy // 5),
                },
                "expires_at": now + timedelta(days=14),
            })
        db.metric_snapshots.insert_many(docs)

    if db.observations.count_documents({"store_id": "store_demo"}) == 0:
        now = datetime.now(timezone.utc)
        events = []
        zones = ["entrance", "aisle_a", "checkout"]
        for i in range(35):
            events.append({
                "store_id": "store_demo",
                "timestamp": now - timedelta(minutes=i * 2),
                "track_id": f"seed-{100+i}",
                "zone_id": zones[i % len(zones)],
                "event_type": "zone_update" if i % 3 else "entry",
                "confidence": 0.71 + (i % 10) * 0.02,
                "expires_at": now + timedelta(days=14),
            })
        db.observations.insert_many(events)
