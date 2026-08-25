"""
Smart Trip Planner, Day-Wise Itineraries, Budget Calculator, and Wishlist Routes.
"""

import json
from datetime import datetime
from bson import ObjectId
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from database.db import get_db, to_object_id
from routes.auth import login_required
from services.recommendation import generate_day_wise_itinerary, get_smart_recommendations

trips_bp = Blueprint("trips", __name__)


@trips_bp.route("/planner", methods=["GET", "POST"])
def planner():
    db = get_db()
    destinations = list(db.destinations.find())

    preselected_dest_id = request.args.get("dest")
    selected_dest = None
    if preselected_dest_id:
        selected_dest = db.destinations.find_one({"_id": to_object_id(preselected_dest_id)})

    interests_list = [
        "Adventure", "Nature", "Historical", "Beach", "Food",
        "Shopping", "Wildlife", "Family", "Photography", "Religious"
    ]

    generated_plan = None
    form_data = {
        "start_location": request.form.get("start_location", "Delhi"),
        "destination_id": request.form.get("destination_id", preselected_dest_id or (str(destinations[0]["_id"]) if destinations else "")),
        "start_date": request.form.get("start_date", "2026-10-10"),
        "end_date": request.form.get("end_date", "2026-10-13"),
        "travelers": request.form.get("travelers", "2"),
        "budget": request.form.get("budget", "12000"),
        "interests": request.form.getlist("interests") or ["Nature", "Adventure"]
    }

    if request.method == "POST":
        dest_id = form_data["destination_id"]
        travelers_count = int(form_data["travelers"])
        budget_val = float(form_data["budget"])
        user_interests = form_data["interests"]

        # Calculate duration days from dates if possible
        try:
            d1 = datetime.strptime(form_data["start_date"], "%Y-%m-%d")
            d2 = datetime.strptime(form_data["end_date"], "%Y-%m-%d")
            days_count = max(1, (d2 - d1).days + 1)
        except Exception:
            days_count = 3

        generated_plan = generate_day_wise_itinerary(
            destination_id=dest_id,
            duration_days=days_count,
            travelers=travelers_count,
            interests=user_interests,
            total_budget=budget_val
        )

        if generated_plan:
            generated_plan["start_location"] = form_data["start_location"]
            generated_plan["start_date"] = form_data["start_date"]
            generated_plan["end_date"] = form_data["end_date"]
            generated_plan["user_budget"] = budget_val
            generated_plan["interests"] = user_interests

    return render_template(
        "planner.html",
        destinations=destinations,
        selected_dest=selected_dest,
        interests_list=interests_list,
        form_data=form_data,
        plan=generated_plan
    )


@trips_bp.route("/trips/save", methods=["POST"])
@login_required
def save_trip():
    user_id = session.get("user_id")
    db = get_db()

    destination_id = request.form.get("destination_id")
    destination_name = request.form.get("destination_name", "Dream Trip")
    start_location = request.form.get("start_location", "Home")
    start_date = request.form.get("start_date")
    end_date = request.form.get("end_date")
    travelers = int(request.form.get("travelers", 2))
    budget = float(request.form.get("budget", 10000))
    interests = request.form.getlist("interests") or request.form.get("interests", "").split(",")
    raw_itinerary = request.form.get("itinerary_json")

    itinerary_data = []
    if raw_itinerary:
        try:
            itinerary_data = json.loads(raw_itinerary)
        except Exception:
            itinerary_data = []

    # If no raw itinerary JSON, regenerate standard day-wise
    if not itinerary_data and destination_id:
        try:
            d1 = datetime.strptime(start_date, "%Y-%m-%d")
            d2 = datetime.strptime(end_date, "%Y-%m-%d")
            days_count = max(1, (d2 - d1).days + 1)
        except Exception:
            days_count = 3
        plan = generate_day_wise_itinerary(destination_id, days_count, travelers, interests, budget)
        if plan:
            itinerary_data = plan.get("itinerary_days", [])

    trip_doc = {
        "user_id": user_id,
        "destination_id": destination_id,
        "destination_name": destination_name,
        "start_location": start_location,
        "start_date": start_date,
        "end_date": end_date,
        "travelers": travelers,
        "budget": budget,
        "interests": [i.strip() for i in interests if i.strip()],
        "itinerary": itinerary_data,
        "status": "planned",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

    res = db.trips.insert_one(trip_doc)
    flash(f"🎉 Trip to {destination_name} has been successfully saved to your account!", "success")
    return redirect(url_for("trips.view_trip", id=str(res.inserted_id)))


@trips_bp.route("/my-trips")
@login_required
def my_trips():
    user_id = session.get("user_id")
    db = get_db()

    trips_list = list(db.trips.find({
        "$or": [{"user_id": user_id}, {"user_id": to_object_id(user_id)}]
    }).sort("_id", -1))
    dest_map = {str(d["_id"]): d for d in db.destinations.find()}

    for t in trips_list:
        dest_obj = dest_map.get(str(t.get("destination_id")))
        t["dest_image"] = dest_obj.get("image") if dest_obj else "https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=600&q=80"
        t["dest_location"] = dest_obj.get("location") if dest_obj else "India"

    return render_template("trips.html", trips=trips_list)


@trips_bp.route("/trip/<id>")
@login_required
def view_trip(id):
    user_id = session.get("user_id")
    db = get_db()

    trip = db.trips.find_one({"_id": to_object_id(id)})

    if not trip:
        flash("Trip not found.", "danger")
        return redirect(url_for("trips.my_trips"))

    if str(trip.get("user_id")) != str(user_id) and session.get("role") != "admin":
        flash("Unauthorized access to this trip.", "danger")
        return redirect(url_for("trips.my_trips"))

    dest = db.destinations.find_one({"_id": to_object_id(trip.get("destination_id"))})

    return render_template("trip_detail.html", trip=trip, destination=dest)


@trips_bp.route("/trip/<id>/delete", methods=["POST"])
@login_required
def delete_trip(id):
    user_id = session.get("user_id")
    db = get_db()

    trip = db.trips.find_one({"_id": to_object_id(id)})
    if trip:
        if str(trip.get("user_id")) == str(user_id) or session.get("role") == "admin":
            db.trips.delete_one({"_id": to_object_id(id)})
            flash("Trip has been deleted.", "info")
        else:
            flash("You do not have permission to delete this trip.", "danger")
    else:
        flash("Trip not found.", "warning")

    return redirect(url_for("trips.my_trips"))


@trips_bp.route("/budget", methods=["GET", "POST"])
def budget_calculator():
    transportation = float(request.form.get("transportation", 2500) if request.method == "POST" else 2500)
    hotel = float(request.form.get("hotel", 4000) if request.method == "POST" else 4000)
    food = float(request.form.get("food", 2000) if request.method == "POST" else 2000)
    activities = float(request.form.get("activities", 1500) if request.method == "POST" else 1500)
    shopping = float(request.form.get("shopping", 1000) if request.method == "POST" else 1000)
    other = float(request.form.get("other", 500) if request.method == "POST" else 500)
    travelers = max(1, int(request.form.get("travelers", 2) if request.method == "POST" else 2))

    total_cost = transportation + hotel + food + activities + shopping + other
    per_person = round(total_cost / travelers)

    breakdown = {
        "transportation": transportation,
        "hotel": hotel,
        "food": food,
        "activities": activities,
        "shopping": shopping,
        "other": other,
        "total": total_cost,
        "per_person": per_person,
        "travelers": travelers
    }

    db = get_db()
    # Suggest destinations that fit within this budget
    suitable_destinations = list(db.destinations.find({"budget": {"$lte": total_cost}}).limit(4))
    if not suitable_destinations:
        suitable_destinations = list(db.destinations.find().sort("budget", 1).limit(4))

    return render_template(
        "budget.html",
        breakdown=breakdown,
        suitable_destinations=suitable_destinations
    )


@trips_bp.route("/wishlist")
@login_required
def wishlist():
    user_id = session.get("user_id")
    db = get_db()

    favorites = list(db.favorites.find({
        "$or": [{"user_id": user_id}, {"user_id": to_object_id(user_id)}]
    }))

    dest_ids = [to_object_id(f["item_id"]) for f in favorites if f.get("item_type") == "destination"]
    dest_str_ids = [str(f["item_id"]) for f in favorites if f.get("item_type") == "destination"]

    hotel_ids = [to_object_id(f["item_id"]) for f in favorites if f.get("item_type") == "hotel"]
    hotel_str_ids = [str(f["item_id"]) for f in favorites if f.get("item_type") == "hotel"]

    rest_ids = [to_object_id(f["item_id"]) for f in favorites if f.get("item_type") == "restaurant"]
    rest_str_ids = [str(f["item_id"]) for f in favorites if f.get("item_type") == "restaurant"]

    fav_destinations = list(db.destinations.find({"_id": {"$in": dest_ids + dest_str_ids}})) if (dest_ids or dest_str_ids) else []
    fav_hotels = list(db.hotels.find({"_id": {"$in": hotel_ids + hotel_str_ids}})) if (hotel_ids or hotel_str_ids) else []
    fav_restaurants = list(db.restaurants.find({"_id": {"$in": rest_ids + rest_str_ids}})) if (rest_ids or rest_str_ids) else []

    return render_template(
        "wishlist.html",
        destinations=fav_destinations,
        hotels=fav_hotels,
        restaurants=fav_restaurants,
        total_items=len(favorites)
    )


@trips_bp.route("/wishlist/toggle", methods=["POST"])
def toggle_wishlist():
    if not session.get("user_id"):
        return jsonify({"success": False, "message": "Please log in to save to wishlist.", "require_login": True}), 401

    user_id = session.get("user_id")
    db = get_db()

    data = request.get_json(silent=True) or request.form
    item_type = data.get("item_type", "destination")
    item_id = str(data.get("item_id", ""))

    if not item_id:
        return jsonify({"success": False, "message": "Invalid item ID"}), 400

    existing = db.favorites.find_one({
        "$or": [{"user_id": user_id}, {"user_id": to_object_id(user_id)}],
        "item_type": item_type,
        "item_id": {"$in": [item_id, to_object_id(item_id)]}
    })

    if existing:
        db.favorites.delete_one({"_id": existing["_id"]})
        is_favorite = False
        message = f"Removed from your wishlist."
    else:
        db.favorites.insert_one({
            "user_id": user_id,
            "item_type": item_type,
            "item_id": item_id,
            "created_at": datetime.now().strftime("%Y-%m-%d")
        })
        is_favorite = True
        message = f"Saved to your wishlist!"

    if request.is_json:
        return jsonify({"success": True, "is_favorite": is_favorite, "message": message})

    flash(message, "success")
    return redirect(request.referrer or url_for("trips.wishlist"))
