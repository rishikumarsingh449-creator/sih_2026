"""
Authentication and User Management Routes for TravelMate.
"""

from functools import wraps
from datetime import datetime
from bson import ObjectId
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from database.db import get_db, to_object_id

auth_bp = Blueprint("auth", __name__)


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("auth.login", next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in with admin privileges.", "warning")
            return redirect(url_for("auth.login", next=request.url))
        if session.get("role") != "admin":
            flash("Access denied: Administrator privileges required.", "danger")
            return redirect(url_for("main.index"))
        return f(*args, **kwargs)
    return decorated_function


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("auth.dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        phone = request.form.get("phone", "").strip()
        city = request.form.get("city", "").strip()

        if not name or not email or not password:
            flash("Please fill in all required fields.", "danger")
            return render_template("register.html", name=name, email=email, phone=phone, city=city)

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("register.html", name=name, email=email, phone=phone, city=city)

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template("register.html", name=name, email=email, phone=phone, city=city)

        db = get_db()
        existing_user = db.users.find_one({"email": email})
        if existing_user:
            flash("An account with this email already exists. Please login.", "warning")
            return redirect(url_for("auth.login"))

        new_user = {
            "name": name,
            "email": email,
            "password": generate_password_hash(password),
            "phone": phone,
            "city": city,
            "role": "user",
            "is_active": True,
            "created_at": datetime.now().strftime("%Y-%m-%d")
        }
        res = db.users.insert_one(new_user)
        user_id = str(res.inserted_id)

        # Automatic login
        session["user_id"] = user_id
        session["name"] = name
        session["email"] = email
        session["role"] = "user"

        flash(f"Welcome to TravelMate, {name}! Your account was created successfully.", "success")
        return redirect(url_for("auth.dashboard"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("auth.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        next_url = request.args.get("next") or request.form.get("next")

        if not email or not password:
            flash("Please provide both email and password.", "danger")
            return render_template("login.html", email=email)

        db = get_db()
        user = db.users.find_one({"email": email})

        if not user or not check_password_hash(user.get("password", ""), password):
            flash("Invalid email or password. Please check your credentials.", "danger")
            return render_template("login.html", email=email)

        if not user.get("is_active", True):
            flash("This account has been deactivated. Please contact support.", "danger")
            return render_template("login.html")

        # Set session details
        session["user_id"] = str(user["_id"])
        session["name"] = user.get("name", "User")
        session["email"] = user.get("email")
        session["role"] = user.get("role", "user")

        flash(f"Welcome back, {user.get('name')}!", "success")
        if next_url and not next_url.startswith("//") and not next_url.startswith("http"):
            return redirect(next_url)
        return redirect(url_for("auth.dashboard"))

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("main.index"))


@auth_bp.route("/dashboard")
@login_required
def dashboard():
    user_id = session.get("user_id")
    db = get_db()

    user = db.users.find_one({"_id": to_object_id(user_id)})
    user_match = {"$or": [{"user_id": user_id}, {"user_id": to_object_id(user_id)}]}

    trips = list(db.trips.find(user_match).sort("_id", -1))
    favorites = list(db.favorites.find(user_match))
    reviews = list(db.reviews.find(user_match))

    # Get details for favorite destinations
    favorite_dest_ids = [to_object_id(f.get("item_id")) for f in favorites if f.get("item_type") == "destination"]
    favorite_dest_str_ids = [str(f.get("item_id")) for f in favorites if f.get("item_type") == "destination"]
    fav_destinations = list(db.destinations.find({"_id": {"$in": favorite_dest_ids + favorite_dest_str_ids}})) if (favorite_dest_ids or favorite_dest_str_ids) else []

    stats = {
        "total_trips": len(trips),
        "total_wishlist": len(favorites),
        "total_reviews": len(reviews)
    }

    return render_template(
        "dashboard.html",
        user=user,
        trips=trips[:4],
        fav_destinations=fav_destinations[:4],
        stats=stats
    )


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user_id = session.get("user_id")
    db = get_db()
    user = db.users.find_one({"_id": to_object_id(user_id)})

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        city = request.form.get("city", "").strip()
        new_password = request.form.get("new_password", "").strip()
        current_password = request.form.get("current_password", "").strip()

        update_fields = {
            "name": name or user.get("name"),
            "phone": phone,
            "city": city
        }

        if new_password:
            if not current_password or not check_password_hash(user.get("password", ""), current_password):
                flash("Current password incorrect. Password was not updated.", "danger")
            elif len(new_password) < 6:
                flash("New password must be at least 6 characters long.", "danger")
            else:
                update_fields["password"] = generate_password_hash(new_password)
                flash("Password updated successfully.", "success")

        db.users.update_one({"_id": to_object_id(user_id)}, {"$set": update_fields})
        session["name"] = update_fields["name"]
        flash("Profile updated successfully.", "success")
        return redirect(url_for("auth.profile"))

    return render_template("profile.html", user=user)
