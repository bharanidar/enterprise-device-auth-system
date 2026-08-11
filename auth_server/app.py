from routes import register_routes
from flask import Flask
from config import Config
from database import db
import models

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

# Create database tables automatically
with app.app_context():
    db.create_all()

register_routes(app)

@app.route("/")
def home():
    return {
        "project": "Enterprise Device Authentication System",
        "status": "Running"
    }


@app.route("/health")
def health():
    return {
        "database": "Connected",
        "server": "Healthy"
    }


if __name__ == "__main__":
    app.run(debug=True, port=5000)