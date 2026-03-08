from flask import request
from flask_socketio import emit, join_room, leave_room


def register_socket_handlers(socketio):
    @socketio.on("connect")
    def handle_connect():
        emit("connected", {"status": "ok", "sid": request.sid})

    @socketio.on("subscribe")
    def handle_subscribe(data):
        store_id = data.get("storeId", "store_demo")
        join_room(store_id)
        emit("subscribed", {"storeId": store_id})

    @socketio.on("unsubscribe")
    def handle_unsubscribe(data):
        store_id = data.get("storeId", "store_demo")
        leave_room(store_id)
        emit("unsubscribed", {"storeId": store_id})
