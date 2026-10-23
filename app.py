from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from flasgger import Swagger

from config import Config
from utils import db
from models import User, Category, Product, Order, order_items
from routes import (
    home_bp,
    warmup_bp,
    users_bp,
    auth_bp,
    categories_bp,
    products_bp,
    orders_bp,
    order_items_bp,
)


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    # Enable CORS so the Next.js frontend (a different origin) can call the API
    # from the browser. Without this, browsers block cross-origin responses.
    CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)
    Migrate(app, db)
    JWTManager(app)
    Swagger(app)

    # Register blueprints
    app.register_blueprint(home_bp)
    app.register_blueprint(warmup_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(order_items_bp)

    return app


# Module-level app instance for WSGI servers (gunicorn app:app)
app = create_app()


if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"])
