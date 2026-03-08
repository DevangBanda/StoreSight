from datetime import datetime, timedelta, timezone

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from prometheus_client import CollectorRegistry, Counter, generate_latest

from ..core.extensions import mongo
from ..repositories.analytics_repository import AnalyticsRepository
from ..repositories.user_repository import UserRepository

api_bp = Blueprint("api", __name__)
analytics_repo = AnalyticsRepository(lambda: mongo.db)
users_repo = UserRepository(lambda: mongo.db)
registry = CollectorRegistry()
http_counter = Counter("shopalytics_http_requests_total", "HTTP requests", ["path"], registry=registry)


@api_bp.before_request
def count_request():
    http_counter.labels(request.path).inc()


@api_bp.get("/health")
def health():
    return jsonify({"status": "ok", "service": "shopalytics-api"})


@api_bp.get("/metrics")
def metrics():
    return generate_latest(registry), 200, {"Content-Type": "text/plain; version=0.0.4"}


@api_bp.post("/auth/login")
def login():
    payload = request.get_json(force=True)
    user = users_repo.verify_password(payload.get("email", ""), payload.get("password", ""))
    if not user:
        return jsonify({"message": "Invalid credentials"}), 401
    token = create_access_token(identity=user["email"], additional_claims={"role": user["role"]})
    return jsonify({"access_token": token, "user": {"email": user["email"], "name": user["name"], "role": user["role"]}})


@api_bp.get("/dashboard/summary")
@jwt_required()
def dashboard_summary():
    store_id = request.args.get("storeId", "store_demo")
    return jsonify(analytics_repo.dashboard_summary(store_id))


@api_bp.get("/dashboard/timeseries")
@jwt_required()
def dashboard_timeseries():
    store_id = request.args.get("storeId", "store_demo")
    minutes = int(request.args.get("minutes", 60))
    return jsonify(analytics_repo.occupancy_timeseries(store_id, minutes))


@api_bp.get("/dashboard/events")
@jwt_required()
def dashboard_events():
    store_id = request.args.get("storeId", "store_demo")
    limit = int(request.args.get("limit", 20))
    return jsonify(analytics_repo.recent_events(store_id, limit))


@api_bp.get("/dashboard/zones")
@jwt_required()
def dashboard_zones():
    store_id = request.args.get("storeId", "store_demo")
    return jsonify(analytics_repo.zone_summary(store_id))


@api_bp.get("/config/zones")
@jwt_required()
def zones():
    store_id = request.args.get("storeId", "store_demo")
    return jsonify(analytics_repo.fetch_zones(store_id))


@api_bp.post("/ingest/metrics")
def ingest_metrics():
    payload = request.get_json(force=True)
    analytics_repo.insert_metric_snapshot(payload)
    return jsonify({"status": "accepted"}), 202


@api_bp.post("/ingest/observation")
def ingest_observation():
    payload = request.get_json(force=True)
    analytics_repo.insert_observation(payload)
    return jsonify({"status": "accepted"}), 202
