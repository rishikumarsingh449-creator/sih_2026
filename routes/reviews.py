"""
Reviews and Rating Management Blueprint for TravelMate.
"""

from datetime import datetime
from bson import ObjectId
from flask import Blueprint, request, redirect, url_for, flash, session
from database.db import get_db, to_object_id
from routes.auth import login_required

reviews_bp = Blueprint("reviews", __name__)


@reviews_bp.route("/review/add", methods=["POST"])
@login_required
def add_review():
    user_id = session.get("user_id")
    user_name = session.get("name", "Traveler")
    db = get_db()

    destination_id = request.form.get("destination_id")
    rating_val = int(request.form.get("rating", 5))
    comment = request.form.get("comment", "").strip()

    if not destination_id or not comment:
        flash("Please provide a rating and written feedback.", "warning")
        return redirect(request.referrer or url_for("main.index"))

    rating_val = max(1, min(rating_val, 5))

    review_doc = {
        "user_id": user_id,
        "user_name": user_name,
        "destination_id": destination_id,
        "rating": rating_val,
        "comment": comment,
        "created_at": datetime.now().strftime("%Y-%m-%d")
    }

    db.reviews.insert_one(review_doc)

    # Recalculate average rating for the destination
    all_dest_reviews = list(db.reviews.find({"destination_id": {"$in": [str(destination_id), to_object_id(destination_id)]}}))
    if all_dest_reviews:
        avg_rating = round(sum(r.get("rating", 5) for r in all_dest_reviews) / len(all_dest_reviews), 1)
        db.destinations.update_one({"_id": to_object_id(destination_id)}, {"$set": {"rating": avg_rating}})

    flash("Thank you! Your review and rating have been posted.", "success")
    return redirect(url_for("destinations.destination_detail", id=destination_id))


@reviews_bp.route("/review/<id>/delete", methods=["POST"])
@login_required
def delete_review(id):
    user_id = session.get("user_id")
    user_role = session.get("role")
    db = get_db()

    review = db.reviews.find_one({"_id": to_object_id(id)})
    if not review:
        flash("Review not found.", "danger")
        return redirect(request.referrer or url_for("main.index"))

    if str(review.get("user_id")) != str(user_id) and user_role != "admin":
        flash("You do not have permission to delete this review.", "danger")
        return redirect(request.referrer or url_for("main.index"))

    dest_id = review.get("destination_id")
    db.reviews.delete_one({"_id": to_object_id(id)})

    # Recalculate average rating
    all_dest_reviews = list(db.reviews.find({"destination_id": {"$in": [str(dest_id), to_object_id(dest_id)]}}))
    if all_dest_reviews:
        avg_rating = round(sum(r.get("rating", 5) for r in all_dest_reviews) / len(all_dest_reviews), 1)
    else:
        avg_rating = 4.5
    db.destinations.update_one({"_id": to_object_id(dest_id)}, {"$set": {"rating": avg_rating}})

    flash("Review deleted successfully.", "info")
    return redirect(request.referrer or url_for("main.index"))
