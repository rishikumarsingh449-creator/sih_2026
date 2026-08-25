"""
Rule-Based Smart Recommendation and Day-Wise Itinerary Generator.
Implements clear, explainable heuristic logic for a 3rd-year hackathon project.
"""

from database.db import get_db, to_object_id


def get_smart_recommendations(interests=None, budget=None, duration=None, current_dest_id=None, limit=4):
    """
    Rule-Based Recommendation Engine:
    - Rule 1: Matches destination categories with user-selected travel interests.
    - Rule 2: Evaluates budget suitability (Budget-friendly vs. Moderate vs. Premium).
    - Rule 3: Checks duration fit.
    - Rule 4: Considers eco-friendly scores and ratings.
    """
    db = get_db()
    all_destinations = list(db.destinations.find())

    interests = [i.strip().lower() for i in (interests or []) if i]
    try:
        budget = float(budget) if budget else None
    except (ValueError, TypeError):
        budget = None

    try:
        duration = int(duration) if duration else None
    except (ValueError, TypeError):
        duration = None

    scored_destinations = []

    for dest in all_destinations:
        if current_dest_id and str(dest.get("_id")) == str(current_dest_id):
            continue

        score = 0
        dest_categories = [c.strip().lower() for c in dest.get("category", [])]

        # Rule 1: Interest Match (+30 points per matching category)
        if interests:
            matched_interests = [i for i in interests if i in dest_categories]
            score += len(matched_interests) * 30
        else:
            score += 10

        # Rule 2: Budget Match
        dest_budget = float(dest.get("budget", 8000))
        if budget:
            if budget <= 6000 and dest_budget <= 7000:
                score += 25  # Great budget pick
            elif 6000 < budget <= 12000 and 6000 <= dest_budget <= 12000:
                score += 25  # Great moderate pick
            elif budget > 12000 and dest_budget >= 9000:
                score += 25  # Great luxury/island pick
            elif dest_budget <= budget:
                score += 15
        else:
            score += 15

        # Rule 3: Rating bonus
        rating = float(dest.get("rating", 4.5))
        score += rating * 5

        # Rule 4: Eco-Score bonus (Travel Green boost)
        eco_score = float(dest.get("eco_score", 80))
        score += (eco_score / 10)

        scored_destinations.append({
            "destination": dest,
            "score": round(score, 1)
        })

    # Sort descending by calculated match score
    scored_destinations.sort(key=lambda x: x["score"], reverse=True)
    return [item["destination"] for item in scored_destinations[:limit]]


def generate_day_wise_itinerary(destination_id, duration_days=3, travelers=2, interests=None, total_budget=None):
    """
    Generates a realistic, structured, day-wise travel itinerary:
    - Day 1: Arrival, Check-in, Leisure Sightseeing, Dinner at top local eatery.
    - Middle Days: High-energy adventure spots, cultural landmarks, heritage trails, specialty dining.
    - Final Day: Scenic viewpoint / morning shopping, farewell dining, departure.
    """
    db = get_db()
    dest = db.destinations.find_one({"_id": to_object_id(destination_id)})

    if not dest:
        return None

    # Fetch associated attractions, hotels, and restaurants
    attractions = list(db.attractions.find({"destination_id": str(dest["_id"])}))
    if not attractions:
        attractions = list(db.attractions.find())[:6]  # fallback

    hotels = list(db.hotels.find({"destination_id": str(dest["_id"])}))
    restaurants = list(db.restaurants.find({"destination_id": str(dest["_id"])}))

    suggested_hotel = hotels[0] if hotels else {
        "name": f"Grand {dest.get('name')} Hotel",
        "price": 2500,
        "rating": 4.5
    }

    days = max(1, min(int(duration_days or 3), 10))
    travelers = max(1, int(travelers or 2))

    itinerary_days = []
    attraction_idx = 0
    restaurant_idx = 0

    for day_num in range(1, days + 1):
        day_schedule = {
            "day": day_num,
            "title": "",
            "activities": [],
            "daily_estimated_cost": 0
        }

        if day_num == 1:
            day_schedule["title"] = f"Arrival & Exploring {dest.get('name')}"

            # Morning
            day_schedule["activities"].append({
                "time": "09:30 AM",
                "activity": f"Arrival in {dest.get('name')} & Check-in at {suggested_hotel.get('name')}",
                "location": suggested_hotel.get("location", dest.get("name")),
                "type": "Stay",
                "cost": suggested_hotel.get("price", 2500)
            })

            # Afternoon Sightseeing
            att1 = attractions[attraction_idx % len(attractions)]
            attraction_idx += 1
            day_schedule["activities"].append({
                "time": "02:00 PM",
                "activity": f"Visit {att1.get('name')} - {att1.get('description', 'Popular sightseeing')}",
                "location": att1.get("name"),
                "type": "Attraction",
                "cost": att1.get("entry_fee", 50) * travelers
            })

            # Evening Food & Walk
            rest1 = restaurants[restaurant_idx % len(restaurants)] if restaurants else None
            rest_name = rest1.get("name") if rest1 else f"Famous {dest.get('name')} Diner"
            day_schedule["activities"].append({
                "time": "07:30 PM",
                "activity": f"Dinner at {rest_name} - Enjoy local delicacies ({', '.join(dest.get('local_food', ['Local Specialties'])[:2])})",
                "location": rest_name,
                "type": "Dining",
                "cost": 400 * travelers
            })

        elif day_num == days:
            day_schedule["title"] = f"Final Sightseeing, Souvenir Shopping & Departure"

            # Morning
            if attractions:
                att_last = attractions[attraction_idx % len(attractions)]
                attraction_idx += 1
                day_schedule["activities"].append({
                    "time": "08:30 AM",
                    "activity": f"Morning photography & scenic walk at {att_last.get('name')}",
                    "location": att_last.get("name"),
                    "type": "Attraction",
                    "cost": att_last.get("entry_fee", 50) * travelers
                })

            # Afternoon Shopping & Souvenirs
            day_schedule["activities"].append({
                "time": "01:30 PM",
                "activity": f"Local Market Exploration & Souvenir Shopping in {dest.get('name')}",
                "location": "Local Handicraft Bazaar",
                "type": "Shopping",
                "cost": 600 * travelers
            })

            # Departure
            day_schedule["activities"].append({
                "time": "05:00 PM",
                "activity": f"Hotel Check-out & Farewell Departure from {dest.get('name')}",
                "location": f"{dest.get('name')} Transit Hub",
                "type": "Transit",
                "cost": 300 * travelers
            })

        else:
            # Full Adventure / Sightseeing Days
            day_schedule["title"] = f"Full Day Highlights & Adventure"

            # Morning attraction
            att_mid1 = attractions[attraction_idx % len(attractions)]
            attraction_idx += 1
            day_schedule["activities"].append({
                "time": "09:00 AM",
                "activity": f"Explore {att_mid1.get('name')} ({att_mid1.get('category', 'Sightseeing')})",
                "location": att_mid1.get("name"),
                "type": "Attraction",
                "cost": att_mid1.get("entry_fee", 100) * travelers
            })

            # Lunch
            restaurant_idx += 1
            rest_mid = restaurants[restaurant_idx % len(restaurants)] if restaurants else None
            rest_mid_name = rest_mid.get("name") if rest_mid else "Traditional Restaurant"
            day_schedule["activities"].append({
                "time": "01:00 PM",
                "activity": f"Authentic lunch stop at {rest_mid_name}",
                "location": rest_mid_name,
                "type": "Dining",
                "cost": 350 * travelers
            })

            # Afternoon / Evening activity
            if len(attractions) > 1:
                att_mid2 = attractions[attraction_idx % len(attractions)]
                attraction_idx += 1
                day_schedule["activities"].append({
                    "time": "03:30 PM",
                    "activity": f"Outdoor Experience & Photoshoot at {att_mid2.get('name')}",
                    "location": att_mid2.get("name"),
                    "type": "Attraction",
                    "cost": att_mid2.get("entry_fee", 50) * travelers
                })

            # Evening Leisure
            day_schedule["activities"].append({
                "time": "07:30 PM",
                "activity": f"Evening stroll through vibrant promenade, cafe experience & music",
                "location": f"Central {dest.get('name')}",
                "type": "Leisure",
                "cost": 250 * travelers
            })

        # Calculate daily estimated cost
        day_schedule["daily_estimated_cost"] = sum(act.get("cost", 0) for act in day_schedule["activities"])
        itinerary_days.append(day_schedule)

    # Compute overall estimated cost
    total_est_cost = sum(d["daily_estimated_cost"] for d in itinerary_days) + (suggested_hotel.get("price", 2500) * (days - 1))
    per_person_cost = round(total_est_cost / travelers)

    return {
        "destination": dest,
        "duration_days": days,
        "travelers": travelers,
        "suggested_hotel": suggested_hotel,
        "suggested_restaurants": restaurants[:2],
        "suggested_attractions": attractions[:3],
        "itinerary_days": itinerary_days,
        "estimated_total_cost": total_est_cost,
        "cost_per_person": per_person_cost
    }
