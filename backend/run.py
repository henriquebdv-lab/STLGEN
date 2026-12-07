from dotenv import load_dotenv

load_dotenv()

from app import create_app
from app.websocket import socketio


app = create_app()


if __name__ == "__main__":
    socketio.run(
        app,
        host="0.0.0.0",
        port=5000,
        debug=app.config["ENVIRONMENT"] == "development",
        allow_unsafe_werkzeug=app.config["ENVIRONMENT"] != "production",
    )
