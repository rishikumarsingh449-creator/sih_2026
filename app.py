"""
TravelMate – Smart Travel & Tourism Planner
Main Flask Application Entrypoint
"""

import os
from pathlib import Path
from flask import Flask, render_template, session
from dotenv import load_dotenv

# Load environment variables from absolute path
BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"
if ENV_PATH.exists():
    load_dotenv(dotenv_path=ENV_PATH, override=True)
else:
    load_dotenv()

from database.db import init_db, get_db
from database.seed_data import seed_database
from routes.auth import auth_bp
from routes.main import main_bp
from routes.destinations import destinations_bp
from routes.trips import trips_bp
from routes.reviews import reviews_bp
from routes.admin import admin_bp
from routes.ai import ai_bp


def create_app():
    """Application factory for TravelMate."""
    app = Flask(__name__)

    # Configuration
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "travelmate_super_secret_key_hackathon_2026")
    app.config["MONGO_URI"] = os.getenv("MONGO_URI", "mongodb://localhost:27017/travelmate_db")

    # Initialize Database & seed initial dataset
    init_db(app)
    try:
        seed_database(force=False)
    except Exception as e:
        print(f"Seed note: {e}")

    # Register Blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(destinations_bp)
    app.register_blueprint(trips_bp)
    app.register_blueprint(reviews_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(ai_bp)

    # Template context processors
    @app.context_processor
    def inject_globals():
        user_id = session.get("user_id")
        user_name = session.get("name")
        user_role = session.get("role")
        db = get_db()
        wishlist_count = 0
        if user_id:
            try:
                wishlist_count = db.favorites.count_documents({"user_id": user_id})
            except Exception:
                wishlist_count = 0
        return {
            "current_user_id": user_id,
            "current_user_name": user_name,
            "current_user_role": user_role,
            "is_logged_in": bool(user_id),
            "is_admin": user_role == "admin",
            "user_wishlist_count": wishlist_count,
            "current_year": 2026
        }

    # Template filters
    @app.template_filter("currency")
    def currency_filter(val):
        try:
            return f"₹{float(val):,.0f}"
        except (ValueError, TypeError):
            return f"₹{val}"

    # Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template("404.html", message="The page or destination you are looking for does not exist."), 404

    @app.errorhandler(500)
    def internal_error(e):
        return render_template("500.html", message="An unexpected error occurred. Please try again."), 500

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("DEBUG", "True").lower() == "true"
    print(f"🚀 TravelMate server running on http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=debug)
