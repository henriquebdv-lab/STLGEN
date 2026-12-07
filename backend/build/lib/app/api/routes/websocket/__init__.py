from flask import Flask

from app.websocket.socket_server import initialize_socketio


def register_websocket(app: Flask) -> None:
    initialize_socketio(app)
