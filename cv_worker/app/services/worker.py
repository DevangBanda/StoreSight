from __future__ import annotations

import math
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from random import randint, random

from pymongo import MongoClient
import socketio

from ..core.config import WorkerSettings   #Load the settings from the configuration file
from ..utils.geometry import point_in_polygon

try:
    import cv2 
except Exception:
    cv2 = None

try:
    from ultralytics import YOLO 
except Exception:
    YOLO = None

SETTINGS = WorkerSettings()


def load_zones(db, store_id: str):
    zones = list(db.zones.find({"store_id": store_id}, {"_id": 0}))
    return zones


def assign_zone(cx, cy, zones):
    for zone in zones:
        if point_in_polygon((cx, cy), zone['polygon']):
            return zone['zone_id']
    return None


def emit_realtime(sio, store_id, occupancy, entries, zone_counts, observation=None):
    payload = {
        'storeId': store_id,
        'occupancy': occupancy,
        'entries': entries,
        'zoneCounts': zone_counts,
        'timestamp': datetime.now(timezone.utc).isoformat(),
    }
    sio.emit('metrics:update', payload, room=store_id)
    if observation:
        sio.emit('observation:new', observation, room=store_id)


def synthetic_loop(db, sio):
    zones = load_zones(db, SETTINGS.store_id)
    tick = 0
    while True:
        occupancy = 8 + int(4 * math.sin(tick / 3)) + randint(0, 2)
        entries = 1 if tick % 6 == 0 else 0
        zone_counts = {
            'entrance': max(0, occupancy // 4),
            'aisle_a': max(1, occupancy // 2),
            'checkout': max(1, occupancy // 5),
        }
        snapshot = {
            'store_id': SETTINGS.store_id,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'occupancy': occupancy,
            'entries': entries,
            'zone_counts': zone_counts,
            'expires_at': datetime.now(timezone.utc) + timedelta(days=14),
        }
        db.metric_snapshots.insert_one(snapshot)
        observation = {
            'storeId': SETTINGS.store_id,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'track_id': f'synth-{tick}',
            'zone_id': ['entrance', 'aisle_a', 'checkout'][tick % 3],
            'event_type': 'entry' if entries else 'zone_update',
            'confidence': round(0.75 + random() * 0.2, 3),
        }
        db.observations.insert_one({**observation, 'store_id': SETTINGS.store_id, 'expires_at': datetime.now(timezone.utc) + timedelta(days=14)})
        emit_realtime(sio, SETTINGS.store_id, occupancy, entries, zone_counts, observation)
        tick += 1
        time.sleep(max(SETTINGS.emit_interval_ms / 1000, 1))


def real_video_loop(db, sio):
    if YOLO is None or cv2 is None:
        synthetic_loop(db, sio)
        return
    source = SETTINGS.camera_source
    print("Opening camera source:", source)

    # allow webcam index like "0"
    if str(source).isdigit():
        source = int(source)

    elif not Path(source).exists() and not str(source).startswith(('rtsp://', 'http://', 'https://')):
        synthetic_loop(db, sio)
        return

    model = YOLO(SETTINGS.model_path)
    capture = cv2.VideoCapture(source, cv2.CAP_AVFOUNDATION)
    if not capture.isOpened():
        synthetic_loop(db, sio)
        return

    zones = load_zones(db, SETTINGS.store_id)
    seen_tracks = set()
    frame_no = 0

    while True:
        ok, frame = capture.read()
        if not ok:
            capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue
        frame_no += 1
        if frame_no % SETTINGS.frame_stride:
            continue

        results = model.track(frame, persist=True, classes=[0], conf=SETTINGS.confidence, iou=SETTINGS.iou, verbose=False)
        occupancy = 0
        entries = 0
        zone_counts = {}
        observation_payloads = []

        for result in results:
            boxes = getattr(result, 'boxes', None)
            if boxes is None or boxes.xyxy is None:
                continue
            ids = boxes.id.tolist() if boxes.id is not None else list(range(len(boxes.xyxy)))
            confs = boxes.conf.tolist() if boxes.conf is not None else [0.5] * len(ids)
            width = frame.shape[1]
            height = frame.shape[0]
            for idx, xyxy in enumerate(boxes.xyxy.tolist()):
                track_id = f"track-{int(ids[idx])}"
                x1, y1, x2, y2 = xyxy
                cx = ((x1 + x2) / 2) / width
                cy = (y2 / height)
                zone_id = assign_zone(cx, cy, zones)
                occupancy += 1
                if zone_id:
                    zone_counts[zone_id] = zone_counts.get(zone_id, 0) + 1
                event_type = 'entry' if track_id not in seen_tracks else 'zone_update'
                if event_type == 'entry':
                    entries += 1
                    seen_tracks.add(track_id)
                obs = {
                    'store_id': SETTINGS.store_id,
                    'timestamp': datetime.now(timezone.utc).isoformat(),
                    'track_id': track_id,
                    'zone_id': zone_id,
                    'event_type': event_type,
                    'confidence': round(float(confs[idx]), 3),
                    'bbox': [round(v, 2) for v in xyxy],
                    'centroid': [round(cx, 4), round(cy, 4)],
                    'expires_at': datetime.now(timezone.utc) + timedelta(days=14),
                }
                observation_payloads.append(obs)

        snapshot = {
            'store_id': SETTINGS.store_id,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'occupancy': occupancy,
            'entries': entries,
            'zone_counts': zone_counts,
            'expires_at': datetime.now(timezone.utc) + timedelta(days=14),
        }
        db.metric_snapshots.insert_one(snapshot)
        if observation_payloads:
            db.observations.insert_many(observation_payloads)
            public_obs = {k: observation_payloads[-1][k] for k in ['timestamp', 'track_id', 'zone_id', 'event_type', 'confidence']}
            public_obs['storeId'] = SETTINGS.store_id
        else:
            public_obs = None
        emit_realtime(sio, SETTINGS.store_id, occupancy, entries, zone_counts, public_obs)
        time.sleep(max(SETTINGS.emit_interval_ms / 1000, 0.5))


def run_worker():
    client = MongoClient(SETTINGS.mongo_uri)
    db = client.get_default_database()
    sio = socketio.RedisManager(SETTINGS.redis_url, channel=SETTINGS.socketio_channel, write_only=True)
    real_video_loop(db, sio)

if __name__ == "__main__":
    run_worker()