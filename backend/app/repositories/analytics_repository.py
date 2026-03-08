from datetime import datetime, timedelta, timezone
from typing import Callable

from ..core.extensions import mongo


class AnalyticsRepository:
    def __init__(self, db_factory: Callable):
        self.db_factory = db_factory

    @property
    def db(self):
        return self.db_factory()

    def insert_metric_snapshot(self, payload: dict):
        payload.setdefault("timestamp", datetime.now(timezone.utc))
        payload.setdefault("expires_at", mongo.ttl_expiry())
        self.db.metric_snapshots.insert_one(payload)

    def insert_observation(self, payload: dict):
        payload.setdefault("timestamp", datetime.now(timezone.utc))
        payload.setdefault("expires_at", mongo.ttl_expiry())
        self.db.observations.insert_one(payload)

    def fetch_zones(self, store_id: str):
        return list(self.db.zones.find({"store_id": store_id}, {"_id": 0}))

    def dashboard_summary(self, store_id: str):
        latest = self.db.metric_snapshots.find_one({"store_id": store_id}, sort=[("timestamp", -1)], projection={"_id": 0}) or {}
        one_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
        entries = self.db.metric_snapshots.aggregate([
            {"$match": {"store_id": store_id, "timestamp": {"$gte": one_hour_ago}}},
            {"$group": {"_id": None, "entries": {"$sum": "$entries"}, "avgOccupancy": {"$avg": "$occupancy"}}},
        ])
        hourly = next(entries, {"entries": 0, "avgOccupancy": 0})
        return {
            "storeId": store_id,
            "liveOccupancy": latest.get("occupancy", 0),
            "entriesLastHour": int(hourly.get("entries", 0)),
            "avgOccupancyLastHour": round(hourly.get("avgOccupancy", 0), 2),
            "activeZones": len(latest.get("zone_counts", {})),
            "lastUpdated": latest.get("timestamp"),
        }

    def occupancy_timeseries(self, store_id: str, minutes: int):
        since = datetime.now(timezone.utc) - timedelta(minutes=minutes)
        cursor = self.db.metric_snapshots.find(
            {"store_id": store_id, "timestamp": {"$gte": since}},
            {"_id": 0, "timestamp": 1, "occupancy": 1, "entries": 1},
        ).sort("timestamp", 1)
        return list(cursor)

    def recent_events(self, store_id: str, limit: int):
        cursor = self.db.observations.find(
            {"store_id": store_id},
            {"_id": 0, "timestamp": 1, "track_id": 1, "zone_id": 1, "event_type": 1, "confidence": 1},
        ).sort("timestamp", -1).limit(limit)
        return list(cursor)

    def zone_summary(self, store_id: str):
        latest = self.db.metric_snapshots.find_one({"store_id": store_id}, sort=[("timestamp", -1)], projection={"_id": 0}) or {}
        dwell_pipeline = [
            {"$match": {"store_id": store_id, "zone_id": {"$ne": None}}},
            {"$sort": {"timestamp": 1}},
            {"$group": {
                "_id": "$zone_id",
                "visits": {"$sum": 1},
                "avgConfidence": {"$avg": "$confidence"},
            }},
            {"$sort": {"visits": -1}},
        ]
        dwell = list(self.db.observations.aggregate(dwell_pipeline))
        zone_counts = latest.get("zone_counts", {})
        enriched = []
        for item in dwell:
            zone_id = item["_id"]
            enriched.append({
                "zoneId": zone_id,
                "visits": item["visits"],
                "avgConfidence": round(item.get("avgConfidence", 0), 3),
                "currentOccupancy": zone_counts.get(zone_id, 0),
            })
        return enriched
