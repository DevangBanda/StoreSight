from os import getenv


class WorkerSettings:
    mongo_uri = getenv('MONGO_URI', 'mongodb://localhost:27017/shopalytics')
    redis_url = getenv('REDIS_URL', 'redis://localhost:6379/0')
    socketio_channel = getenv('SOCKETIO_CHANNEL', 'shopalytics')

    camera_source = getenv('WORKER_CAMERA_SOURCE', '0')

    model_path = getenv('WORKER_MODEL_PATH', 'yolov8n.pt')
    confidence = float(getenv('WORKER_CONFIDENCE', '0.35'))
    iou = float(getenv('WORKER_IOU', '0.45'))
    frame_stride = int(getenv('WORKER_FRAME_STRIDE', '2'))
    emit_interval_ms = int(getenv('WORKER_EMIT_INTERVAL_MS', '1000'))
    store_id = getenv('WORKER_SAMPLE_STORE_ID', 'store_demo')