"""
Destinations, Hotels, Restaurants, Attractions, Weather, and Map Routes.
"""

from bson import ObjectId
from flask import Blueprint, render_template, request, jsonify, session
from database.db import get_db, to_object_id
from services.weather import get_weather
from services.recommendation import get_smart_recommendations

destinations_bp = Blueprint("destinations", __name__)


@destinations_bp.route("/explore")
def explore():
    db = get_db()
    query = {}

    search = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    max_budget = request.args.get("budget", "").strip()
    min_rating = request.args.get("rating", "").strip()
    sort_by = request.args.get("sort", "rating_desc")

    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"location": {"$regex": search, "$options": "i"}},
            {"state": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}}
        ]

    if category and category != "All":
        query["category"] = category

    if max_budget:
        try:
            query["budget"] = {"$lte": float(max_budget)}
        except ValueError:
            pass

    if min_rating:
        try:
            query["rating"] = {"$gte": float(min_rating)}
        except ValueError:
            pass

    cursor = db.destinations.find(query)

    # Sort handling
    if sort_by == "rating_desc":
        cursor.sort("rating", -1)
    elif sort_by == "budget_asc":
        cursor.sort("budget", 1)
    elif sort_by == "budget_desc":
        cursor.sort("budget", -1)
    elif sort_by == "name_asc":
        cursor.sort("name", 1)
    elif sort_by == "eco_desc":
        cursor.sort("eco_score", -1)

    destinations = list(cursor)

    # User wishlist IDs
    user_id = session.get("user_id")
    wishlist_dest_ids = set()
    if user_id:
        favs = db.favorites.find({"user_id": user_id, "item_type": "destination"})
        wishlist_dest_ids = {str(f.get("item_id")) for f in favs}

    all_categories = ["Adventure", "Nature", "Historical", "Beach", "Wildlife", "Religious", "Family", "Food", "Shopping"]

    return render_template(
        "explore.html",
        destinations=destinations,
        search=search,
        selected_category=category,
        max_budget=max_budget,
        min_rating=min_rating,
        sort_by=sort_by,
        categories=all_categories,
        wishlist_dest_ids=wishlist_dest_ids,
        total_count=len(destinations)
    )


@destinations_bp.route("/destination/<id>")
def destination_detail(id):
    db = get_db()
    dest = db.destinations.find_one({"_id": to_object_id(id)})

    if not dest:
        return render_template("404.html", message="Destination not found"), 404

    dest_id_str = str(dest["_id"])
    dest_id_obj = to_object_id(dest["_id"])
    dest_id_match = {"$in": [dest_id_str, dest_id_obj]}

    attractions = list(db.attractions.find({"destination_id": dest_id_match}))
    hotels = list(db.hotels.find({"destination_id": dest_id_match}))
    restaurants = list(db.restaurants.find({"destination_id": dest_id_match}))
    reviews = list(db.reviews.find({"destination_id": dest_id_match}).sort("_id", -1))

    # Weather
    weather = get_weather(
        dest.get("name"),
        lat=dest.get("latitude"),
        lon=dest.get("longitude")
    )

    # Smart recommendations (rule-based similar destinations)
    recommended_destinations = get_smart_recommendations(
        interests=dest.get("category", []),
        budget=dest.get("budget"),
        current_dest_id=dest["_id"],
        limit=3
    )

    # Wishlist check
    user_id = session.get("user_id")
    is_in_wishlist = False
    if user_id:
        is_in_wishlist = db.favorites.find_one({
            "$or": [{"user_id": user_id}, {"user_id": to_object_id(user_id)}],
            "item_type": "destination",
            "item_id": {"$in": [dest_id_str, dest_id_obj]}
        }) is not None

    return render_template(
        "destination.html",
        destination=dest,
        attractions=attractions,
        hotels=hotels,
        restaurants=restaurants,
        reviews=reviews,
        weather=weather,
        recommendations=recommended_destinations,
        is_in_wishlist=is_in_wishlist
    )


@destinations_bp.route("/hotels")
def hotels():
    db = get_db()
    query = {}

    search = request.args.get("q", "").strip()
    hotel_type = request.args.get("type", "").strip()
    max_price = request.args.get("price", "").strip()
    min_rating = request.args.get("rating", "").strip()

    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"location": {"$regex": search, "$options": "i"}}
        ]

    if hotel_type and hotel_type != "All":
        query["hotel_type"] = hotel_type

    if max_price:
        try:
            query["price"] = {"$lte": float(max_price)}
        except ValueError:
            pass

    if min_rating:
        try:
            query["rating"] = {"$gte": float(min_rating)}
        except ValueError:
            pass

    hotel_list = list(db.hotels.find(query).sort("rating", -1))

    # Add destination name mapping for quick reference
    dest_map = {str(d["_id"]): d["name"] for d in db.destinations.find()}
    for h in hotel_list:
        h["dest_name"] = dest_map.get(str(h.get("destination_id")), "Top Destination")

    # Wishlist check
    user_id = session.get("user_id")
    wishlist_hotel_ids = set()
    if user_id:
        favs = db.favorites.find({"user_id": user_id, "item_type": "hotel"})
        wishlist_hotel_ids = {str(f.get("item_id")) for f in favs}

    hotel_types = ["Budget", "Standard", "Luxury", "Resort", "Hostel", "Homestay"]

    return render_template(
        "hotels.html",
        hotels=hotel_list,
        hotel_types=hotel_types,
        selected_type=hotel_type,
        search=search,
        max_price=max_price,
        min_rating=min_rating,
        wishlist_hotel_ids=wishlist_hotel_ids
    )


@destinations_bp.route("/restaurants")
def restaurants():
    db = get_db()
    query = {}

    search = request.args.get("q", "").strip()
    cuisine = request.args.get("cuisine", "").strip()
    price_range = request.args.get("price", "").strip()
    min_rating = request.args.get("rating", "").strip()

    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"location": {"$regex": search, "$options": "i"}},
            {"popular_dishes": {"$regex": search, "$options": "i"}}
        ]

    if cuisine and cuisine != "All":
        query["cuisine"] = cuisine

    if price_range and price_range != "All":
        query["price_range"] = price_range

    if min_rating:
        try:
            query["rating"] = {"$gte": float(min_rating)}
        except ValueError:
            pass

    restaurant_list = list(db.restaurants.find(query).sort("rating", -1))

    dest_map = {str(d["_id"]): d["name"] for d in db.destinations.find()}
    for r in restaurant_list:
        r["dest_name"] = dest_map.get(str(r.get("destination_id")), "Popular Hub")

    user_id = session.get("user_id")
    wishlist_rest_ids = set()
    if user_id:
        favs = db.favorites.find({"user_id": user_id, "item_type": "restaurant"})
        wishlist_rest_ids = {str(f.get("item_id")) for f in favs}

    cuisines = ["Indian", "North Indian", "South Indian", "Chinese", "Street Food", "Vegetarian", "Local Cuisine"]

    return render_template(
        "restaurants.html",
        restaurants=restaurant_list,
        cuisines=cuisines,
        selected_cuisine=cuisine,
        price_range=price_range,
        min_rating=min_rating,
        search=search,
        wishlist_rest_ids=wishlist_rest_ids
    )


@destinations_bp.route("/attractions")
def attractions():
    db = get_db()
    query = {}

    category = request.args.get("category", "").strip()
    search = request.args.get("q", "").strip()

    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}}
        ]

    if category and category != "All":
        query["category"] = category

    attraction_list = list(db.attractions.find(query))

    dest_map = {str(d["_id"]): d["name"] for d in db.destinations.find()}
    for a in attraction_list:
        a["dest_name"] = dest_map.get(str(a.get("destination_id")), "Sightseeing")

    categories = ["Adventure", "Historical", "Nature", "Religious", "Beach", "Wildlife", "Family", "Photography"]

    return render_template(
        "attractions.html",
        attractions=attraction_list,
        categories=categories,
        selected_category=category,
        search=search
    )


@destinations_bp.route("/weather", methods=["GET", "POST"])
def weather_page():
    db = get_db()
    dest_name = request.args.get("city", "").strip() or request.form.get("city", "Manali")

    dest = db.destinations.find_one({"name": {"$regex": f"^{dest_name}", "$options": "i"}})
    lat = dest.get("latitude") if dest else None
    lon = dest.get("longitude") if dest else None

    weather_data = get_weather(dest_name, lat=lat, lon=lon)
    dest_list = list(db.destinations.find({}, {"name": 1, "state": 1}))

    return render_template(
        "weather.html",
        city=dest_name,
        destination=dest,
        weather=weather_data,
        destinations=dest_list
    )


@destinations_bp.route("/map")
def map_page():
    db = get_db()
    destinations = list(db.destinations.find())
    return render_template("map.html", destinations=destinations)


@destinations_bp.route("/api/map-data")
def map_data_api():
    """Returns GeoJSON / Marker list for Leaflet.js."""
    db = get_db()
    destinations = list(db.destinations.find())
    hotels = list(db.hotels.find())
    restaurants = list(db.restaurants.find())
    attractions = list(db.attractions.find())

    markers = []

    # Map destinations
    for d in destinations:
        if d.get("latitude") and d.get("longitude"):
            markers.append({
                "type": "destination",
                "id": str(d["_id"]),
                "name": d.get("name"),
                "location": d.get("location"),
                "category": ", ".join(d.get("category", [])),
                "budget": f"₹{d.get('budget', 0):,}",
                "rating": d.get("rating", 4.5),
                "image": d.get("image"),
                "lat": float(d["latitude"]),
                "lng": float(d["longitude"]),
                "url": f"/destination/{d['_id']}"
            })

            # Add nearby offsets for demo attractions, hotels, restaurants around destination
            d_lat = float(d["latitude"])
            d_lng = float(d["longitude"])

            # Destination's attractions
            d_attractions = [a for a in attractions if a.get("destination_id") == str(d["_id"])]
            for i, att in enumerate(d_attractions[:3]):
                offset_lat = (i + 1) * 0.015 * (-1 if i % 2 == 1 else 1)
                offset_lng = (i + 1) * 0.012 * (1 if i % 2 == 1 else -1)
                markers.append({
                    "type": "attraction",
                    "id": str(att.get("_id")),
                    "name": att.get("name"),
                    "location": d.get("name"),
                    "category": att.get("category", "Attraction"),
                    "entry_fee": f"₹{att.get('entry_fee', 0)}",
                    "rating": 4.6,
                    "image": att.get("image"),
                    "lat": d_lat + offset_lat,
                    "lng": d_lng + offset_lng,
                    "url": f"/destination/{d['_id']}#attractions"
                })

            # Destination's hotels
            d_hotels = [h for h in hotels if h.get("destination_id") == str(d["_id"])]
            for i, hot in enumerate(d_hotels[:2]):
                offset_lat = (i + 1) * 0.009 * (1 if i % 2 == 0 else -1)
                offset_lng = (i + 1) * 0.018 * (-1 if i % 2 == 0 else 1)
                markers.append({
                    "type": "hotel",
                    "id": str(hot.get("_id")),
                    "name": hot.get("name"),
                    "location": hot.get("location"),
                    "category": f"{hot.get('hotel_type', 'Hotel')} • ₹{hot.get('price', 2000)}/night",
                    "rating": hot.get("rating", 4.3),
                    "image": hot.get("image"),
                    "lat": d_lat + offset_lat,
                    "lng": d_lng + offset_lng,
                    "url": f"/hotels?q={hot.get('name')}"
                })

            # Destination's restaurants
            d_restaurants = [r for r in restaurants if r.get("destination_id") == str(d["_id"])]
            for i, rest in enumerate(d_restaurants[:2]):
                offset_lat = (i + 1) * 0.012 * (-1 if i % 2 == 0 else 1)
                offset_lng = (i + 1) * 0.008 * (-1 if i % 2 == 0 else 1)
                markers.append({
                    "type": "restaurant",
                    "id": str(rest.get("_id")),
                    "name": rest.get("name"),
                    "location": rest.get("location"),
                    "category": f"{rest.get('cuisine', 'Cuisine')} ({rest.get('price_range', '₹₹')})",
                    "rating": rest.get("rating", 4.5),
                    "image": rest.get("image"),
                    "lat": d_lat + offset_lat,
                    "lng": d_lng + offset_lng,
                    "url": f"/restaurants?q={rest.get('name')}"
                })

    return jsonify({"markers": markers})
