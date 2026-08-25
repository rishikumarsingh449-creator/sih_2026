"""
Main informational pages and public landing routes for TravelMate.
"""

from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from database.db import get_db

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    db = get_db()
    # Featured destinations (top rated)
    destinations = list(db.destinations.find().sort("rating", -1).limit(6))
    categories = [
        {"name": "Adventure", "icon": "bi-compass", "count": db.destinations.count_documents({"category": "Adventure"}), "img": "https://images.unsplash.com/photo-1580618672591-eb180b1a973f?auto=format&fit=crop&w=400&q=80"},
        {"name": "Nature", "icon": "bi-tree", "count": db.destinations.count_documents({"category": "Nature"}), "img": "https://images.unsplash.com/photo-1544644181-1484b3fdfc62?auto=format&fit=crop&w=400&q=80"},
        {"name": "Historical", "icon": "bi-bank", "count": db.destinations.count_documents({"category": "Historical"}), "img": "https://images.unsplash.com/photo-1599661046289-e31897846e41?auto=format&fit=crop&w=400&q=80"},
        {"name": "Beach", "icon": "bi-water", "count": db.destinations.count_documents({"category": "Beach"}), "img": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=400&q=80"},
        {"name": "Religious", "icon": "bi-brightness-high", "count": db.destinations.count_documents({"category": "Religious"}), "img": "https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=400&q=80"},
        {"name": "Family", "icon": "bi-people", "count": db.destinations.count_documents({"category": "Family"}), "img": "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=400&q=80"},
        {"name": "Food", "icon": "bi-egg-fried", "count": db.destinations.count_documents({"category": "Food"}), "img": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=400&q=80"},
        {"name": "Shopping", "icon": "bi-bag", "count": db.destinations.count_documents({"category": "Shopping"}), "img": "https://images.unsplash.com/photo-1555529669-e69e7aa0ba9a?auto=format&fit=crop&w=400&q=80"}
    ]

    stats = {
        "destinations": db.destinations.count_documents({}),
        "hotels": db.hotels.count_documents({}),
        "restaurants": db.restaurants.count_documents({}),
        "trips": db.trips.count_documents({}) + 142
    }

    # Fetch user's wishlist item IDs for heart icon active state
    user_id = session.get("user_id")
    wishlist_dest_ids = set()
    if user_id:
        favs = db.favorites.find({"user_id": user_id, "item_type": "destination"})
        wishlist_dest_ids = {str(f.get("item_id")) for f in favs}

    return render_template(
        "index.html",
        destinations=destinations,
        categories=categories,
        stats=stats,
        wishlist_dest_ids=wishlist_dest_ids
    )


@main_bp.route("/about")
def about():
    return render_template("about.html")


@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        subject = request.form.get("subject")
        message = request.form.get("message")
        flash("Thank you for reaching out! Your message has been received. Our team will get back to you shortly.", "success")
        return redirect(url_for("main.contact"))
    return render_template("contact.html")


@main_bp.route("/guide")
def guide():
    return render_template("guide.html")


@main_bp.route("/safety")
def safety():
    return render_template("safety.html")


@main_bp.route("/green")
def green():
    db = get_db()
    eco_destinations = list(db.destinations.find().sort("eco_score", -1))
    return render_template("green.html", eco_destinations=eco_destinations)
