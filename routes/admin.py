"""
Admin Dashboard and Full CRUD Management Routes for TravelMate.
"""

from bson import ObjectId
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.db import get_db, to_object_id
from routes.auth import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@admin_required
def dashboard():
    db = get_db()
    stats = {
        "total_users": db.users.count_documents({}),
        "total_destinations": db.destinations.count_documents({}),
        "total_trips": db.trips.count_documents({}),
        "total_hotels": db.hotels.count_documents({}),
        "total_restaurants": db.restaurants.count_documents({}),
        "total_attractions": db.attractions.count_documents({}),
        "total_reviews": db.reviews.count_documents({})
    }

    recent_users = list(db.users.find().sort("_id", -1).limit(5))
    recent_trips = list(db.trips.find().sort("_id", -1).limit(5))
    recent_reviews = list(db.reviews.find().sort("_id", -1).limit(5))

    return render_template(
        "admin/dashboard.html",
        stats=stats,
        recent_users=recent_users,
        recent_trips=recent_trips,
        recent_reviews=recent_reviews
    )


# ---------------------- DESTINATIONS CRUD ----------------------
@admin_bp.route("/destinations")
@admin_required
def destinations_list():
    db = get_db()
    destinations = list(db.destinations.find().sort("name", 1))
    return render_template("admin/destinations.html", destinations=destinations)


@admin_bp.route("/destinations/add", methods=["POST"])
@admin_required
def destination_add():
    db = get_db()
    name = request.form.get("name", "").strip()
    location = request.form.get("location", "").strip()
    state = request.form.get("state", "").strip()
    description = request.form.get("description", "").strip()
    categories = [c.strip() for c in request.form.get("category", "").split(",") if c.strip()]
    budget = float(request.form.get("budget", 8000))
    best_time = request.form.get("best_time", "October to March")
    rating = float(request.form.get("rating", 4.5))
    eco_score = int(request.form.get("eco_score", 80))
    latitude = float(request.form.get("latitude", 20.5937))
    longitude = float(request.form.get("longitude", 78.9629))
    image = request.form.get("image", "").strip() or "https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=1200&q=80"
    things_to_do = [t.strip() for t in request.form.get("things_to_do", "").split(",") if t.strip()]
    local_food = [f.strip() for f in request.form.get("local_food", "").split(",") if f.strip()]

    new_dest = {
        "name": name,
        "location": location,
        "state": state,
        "description": description,
        "category": categories or ["Nature"],
        "budget": budget,
        "best_time": best_time,
        "recommended_duration": request.form.get("recommended_duration", "3 to 4 Days"),
        "rating": rating,
        "eco_score": eco_score,
        "latitude": latitude,
        "longitude": longitude,
        "image": image,
        "things_to_do": things_to_do,
        "local_food": local_food
    }

    db.destinations.insert_one(new_dest)
    flash(f"Destination '{name}' created successfully!", "success")
    return redirect(url_for("admin.destinations_list"))


@admin_bp.route("/destinations/edit/<id>", methods=["POST"])
@admin_required
def destination_edit(id):
    db = get_db()
    name = request.form.get("name", "").strip()
    location = request.form.get("location", "").strip()
    state = request.form.get("state", "").strip()
    description = request.form.get("description", "").strip()
    categories = [c.strip() for c in request.form.get("category", "").split(",") if c.strip()]
    budget = float(request.form.get("budget", 8000))
    best_time = request.form.get("best_time", "October to March")
    rating = float(request.form.get("rating", 4.5))
    eco_score = int(request.form.get("eco_score", 80))
    latitude = float(request.form.get("latitude", 20.5937))
    longitude = float(request.form.get("longitude", 78.9629))
    image = request.form.get("image", "").strip()
    things_to_do = [t.strip() for t in request.form.get("things_to_do", "").split(",") if t.strip()]
    local_food = [f.strip() for f in request.form.get("local_food", "").split(",") if f.strip()]

    update_fields = {
        "name": name,
        "location": location,
        "state": state,
        "description": description,
        "category": categories,
        "budget": budget,
        "best_time": best_time,
        "recommended_duration": request.form.get("recommended_duration", "3 to 4 Days"),
        "rating": rating,
        "eco_score": eco_score,
        "latitude": latitude,
        "longitude": longitude,
        "things_to_do": things_to_do,
        "local_food": local_food
    }
    if image:
        update_fields["image"] = image

    db.destinations.update_one({"_id": to_object_id(id)}, {"$set": update_fields})
    flash(f"Destination '{name}' updated successfully.", "success")
    return redirect(url_for("admin.destinations_list"))


@admin_bp.route("/destinations/delete/<id>", methods=["POST"])
@admin_required
def destination_delete(id):
    db = get_db()
    db.destinations.delete_one({"_id": to_object_id(id)})
    flash("Destination deleted successfully.", "info")
    return redirect(url_for("admin.destinations_list"))


# ---------------------- HOTELS CRUD ----------------------
@admin_bp.route("/hotels")
@admin_required
def hotels_list():
    db = get_db()
    hotels = list(db.hotels.find())
    destinations = list(db.destinations.find())
    dest_map = {str(d["_id"]): d["name"] for d in destinations}
    for h in hotels:
        h["dest_name"] = dest_map.get(str(h.get("destination_id")), "Unknown")
    return render_template("admin/hotels.html", hotels=hotels, destinations=destinations)


@admin_bp.route("/hotels/add", methods=["POST"])
@admin_required
def hotel_add():
    db = get_db()
    name = request.form.get("name", "").strip()
    destination_id = request.form.get("destination_id")
    location = request.form.get("location", "").strip()
    price = float(request.form.get("price", 2000))
    rating = float(request.form.get("rating", 4.3))
    hotel_type = request.form.get("hotel_type", "Standard")
    facilities = [f.strip() for f in request.form.get("facilities", "").split(",") if f.strip()]
    image = request.form.get("image", "").strip() or "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80"

    new_hotel = {
        "name": name,
        "destination_id": destination_id,
        "location": location,
        "price": price,
        "rating": rating,
        "hotel_type": hotel_type,
        "facilities": facilities or ["WiFi", "AC", "Room Service"],
        "image": image
    }
    db.hotels.insert_one(new_hotel)
    flash(f"Hotel '{name}' added successfully!", "success")
    return redirect(url_for("admin.hotels_list"))


@admin_bp.route("/hotels/edit/<id>", methods=["POST"])
@admin_required
def hotel_edit(id):
    db = get_db()
    update_data = {
        "name": request.form.get("name", "").strip(),
        "destination_id": request.form.get("destination_id"),
        "location": request.form.get("location", "").strip(),
        "price": float(request.form.get("price", 2000)),
        "rating": float(request.form.get("rating", 4.3)),
        "hotel_type": request.form.get("hotel_type", "Standard"),
        "facilities": [f.strip() for f in request.form.get("facilities", "").split(",") if f.strip()],
        "image": request.form.get("image", "").strip()
    }
    db.hotels.update_one({"_id": to_object_id(id)}, {"$set": update_data})
    flash("Hotel updated successfully.", "success")
    return redirect(url_for("admin.hotels_list"))


@admin_bp.route("/hotels/delete/<id>", methods=["POST"])
@admin_required
def hotel_delete(id):
    db = get_db()
    db.hotels.delete_one({"_id": to_object_id(id)})
    flash("Hotel deleted successfully.", "info")
    return redirect(url_for("admin.hotels_list"))


# ---------------------- RESTAURANTS CRUD ----------------------
@admin_bp.route("/restaurants")
@admin_required
def restaurants_list():
    db = get_db()
    restaurants = list(db.restaurants.find())
    destinations = list(db.destinations.find())
    dest_map = {str(d["_id"]): d["name"] for d in destinations}
    for r in restaurants:
        r["dest_name"] = dest_map.get(str(r.get("destination_id")), "Unknown")
    return render_template("admin/restaurants.html", restaurants=restaurants, destinations=destinations)


@admin_bp.route("/restaurants/add", methods=["POST"])
@admin_required
def restaurant_add():
    db = get_db()
    name = request.form.get("name", "").strip()
    destination_id = request.form.get("destination_id")
    cuisine = request.form.get("cuisine", "Indian")
    price_range = request.form.get("price_range", "₹₹")
    rating = float(request.form.get("rating", 4.5))
    location = request.form.get("location", "").strip()
    popular_dishes = [d.strip() for d in request.form.get("popular_dishes", "").split(",") if d.strip()]
    image = request.form.get("image", "").strip() or "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=600&q=80"

    new_rest = {
        "name": name,
        "destination_id": destination_id,
        "cuisine": cuisine,
        "price_range": price_range,
        "rating": rating,
        "location": location,
        "popular_dishes": popular_dishes,
        "image": image
    }
    db.restaurants.insert_one(new_rest)
    flash(f"Restaurant '{name}' added successfully!", "success")
    return redirect(url_for("admin.restaurants_list"))


@admin_bp.route("/restaurants/delete/<id>", methods=["POST"])
@admin_required
def restaurant_delete(id):
    db = get_db()
    db.restaurants.delete_one({"_id": to_object_id(id)})
    flash("Restaurant deleted successfully.", "info")
    return redirect(url_for("admin.restaurants_list"))


# ---------------------- ATTRACTIONS CRUD ----------------------
@admin_bp.route("/attractions")
@admin_required
def attractions_list():
    db = get_db()
    attractions = list(db.attractions.find())
    destinations = list(db.destinations.find())
    dest_map = {str(d["_id"]): d["name"] for d in destinations}
    for a in attractions:
        a["dest_name"] = dest_map.get(str(a.get("destination_id")), "Unknown")
    return render_template("admin/attractions.html", attractions=attractions, destinations=destinations)


@admin_bp.route("/attractions/add", methods=["POST"])
@admin_required
def attraction_add():
    db = get_db()
    name = request.form.get("name", "").strip()
    destination_id = request.form.get("destination_id")
    description = request.form.get("description", "").strip()
    category = request.form.get("category", "Sightseeing")
    entry_fee = float(request.form.get("entry_fee", 50))
    image = request.form.get("image", "").strip() or "https://images.unsplash.com/photo-1580618672591-eb180b1a973f?auto=format&fit=crop&w=600&q=80"

    new_att = {
        "name": name,
        "destination_id": destination_id,
        "description": description,
        "category": category,
        "entry_fee": entry_fee,
        "image": image,
        "recommended_time": request.form.get("recommended_time", "2 Hours")
    }
    db.attractions.insert_one(new_att)
    flash(f"Attraction '{name}' added successfully!", "success")
    return redirect(url_for("admin.attractions_list"))


@admin_bp.route("/attractions/delete/<id>", methods=["POST"])
@admin_required
def attraction_delete(id):
    db = get_db()
    db.attractions.delete_one({"_id": to_object_id(id)})
    flash("Attraction deleted successfully.", "info")
    return redirect(url_for("admin.attractions_list"))


# ---------------------- USERS & REVIEWS CONTROL ----------------------
@admin_bp.route("/users")
@admin_required
def users_list():
    db = get_db()
    users = list(db.users.find().sort("created_at", -1))
    return render_template("admin/users.html", users=users)


@admin_bp.route("/users/toggle-status/<id>", methods=["POST"])
@admin_required
def user_toggle_status(id):
    db = get_db()
    user = db.users.find_one({"_id": to_object_id(id)})
    if user:
        if str(user["_id"]) == session.get("user_id"):
            flash("You cannot deactivate your own account.", "warning")
        else:
            new_status = not user.get("is_active", True)
            db.users.update_one({"_id": to_object_id(id)}, {"$set": {"is_active": new_status}})
            flash(f"User status updated to {'Active' if new_status else 'Inactive'}.", "info")
    return redirect(url_for("admin.users_list"))


@admin_bp.route("/reviews")
@admin_required
def reviews_list():
    db = get_db()
    reviews = list(db.reviews.find().sort("_id", -1))
    dest_map = {str(d["_id"]): d["name"] for d in db.destinations.find()}
    for r in reviews:
        r["dest_name"] = dest_map.get(str(r.get("destination_id")), "Destination")
    return render_template("admin/reviews.html", reviews=reviews)


@admin_bp.route("/reviews/delete/<id>", methods=["POST"])
@admin_required
def review_delete(id):
    db = get_db()
    db.reviews.delete_one({"_id": to_object_id(id)})
    flash("Review removed by moderator.", "info")
    return redirect(url_for("admin.reviews_list"))
