from gevent import monkey
monkey.patch_all()

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_socketio import SocketIO

from .core.config import get_settings
from .core.extensions import mongo
from .services.seed_service import seed_demo_data

jwt = JWTManager()
socketio = SocketIO(cors_allowed_origins="*", async_mode="gevent")


def create_app() -> Flask:
    app = Flask(__name__)
    settings = get_settings()
    app.config.update(settings.as_flask_config())

    CORS(app, resources={r"/api/*": {"origins": settings.cors_origins}})
    jwt.init_app(app)
    mongo.init_app(app)
    socketio.init_app(
        app,
        message_queue=settings.redis_url,
        channel=settings.socketio_channel,
        cors_allowed_origins=settings.cors_origins,
    )

    from .api.routes import api_bp
    app.register_blueprint(api_bp, url_prefix="/api")

    from .sockets.handlers import register_socket_handlers
    register_socket_handlers(socketio)

    with app.app_context():
        mongo.ensure_indexes()
        seed_demo_data(mongo.db)

    return app
