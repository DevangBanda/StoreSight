# Shopalytics Architecture

## Runtime flow
1. The CV worker reads a video stream or local demo clip.
2. YOLOv8 tracking detects people and assigns track IDs.
3. Normalized centroids are mapped to configured store zones.
4. Observations and aggregated metric snapshots are written to MongoDB.
5. Redis-backed Socket.IO events stream the latest metrics to the dashboard.
6. The React frontend combines historical REST data with live socket updates.

## Collections
### users
Authentication records for dashboard access.

### zones
Normalized polygons that describe in-store regions.

### observations
Low-level telemetry for tracked customer movement.
- `track_id`
- `zone_id`
- `confidence`
- `bbox`
- `centroid`
- `timestamp`

### metric_snapshots
Rolling analytics snapshots.
- `occupancy`
- `entries`
- `zone_counts`
- `timestamp`

## Production considerations
- Place Redis and MongoDB on private subnets.
- Store secrets in a secret manager rather than `.env`.
- Replace plaintext seed credentials with hashed passwords before public deployment.
- Tune YOLO model size and frame stride based on hardware budget.
