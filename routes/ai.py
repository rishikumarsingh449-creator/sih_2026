"""
AI Routes for TravelMate (Flask / Python)
"""

from flask import Blueprint, render_template, request, jsonify
from database.db import get_db
from services.ai import (
    generate_travel_chat_response,
    generate_ai_itinerary,
    generate_ai_packing_list
)

ai_bp = Blueprint("ai", __name__)


@ai_bp.route("/ai-assistant", methods=["GET"])
def ai_assistant():
    db = get_db()
    destinations = list(db.destinations.find({}, {"name": 1, "location": 1, "image": 1}))
    return render_template("ai_assistant.html", destinations=destinations)


@ai_bp.route("/ai-packing", methods=["GET"])
def ai_packing():
    db = get_db()
    destinations = list(db.destinations.find({}, {"name": 1, "location": 1}))
    dest_param = request.args.get("destination", "Manali")
    duration_param = int(request.args.get("duration", 4))
    season_param = request.args.get("season", "Pleasant / Spring")
    style_param = request.args.get("travelStyle", "Adventure & Sightseeing")

    packing_list = generate_ai_packing_list(
        destination=dest_param,
        duration=duration_param,
        season=season_param,
        travel_style=style_param
    )

    return render_template(
        "ai_packing.html",
        destinations=destinations,
        packingList=packing_list,
        params={
            "destination": dest_param,
            "duration": duration_param,
            "season": season_param,
            "travelStyle": style_param
        }
    )


@ai_bp.route("/api/ai/chat", methods=["POST"])
def api_ai_chat():
    data = request.get_json() or {}
    message = data.get("message", "").strip()
    if not message:
        return jsonify({"success": False, "error": "Message is required"}), 400

    res = generate_travel_chat_response(
        message=message,
        history=data.get("history", []),
        context=data.get("context", {}),
        destination=data.get("destination", "")
    )
    return jsonify({"success": True, "reply": res["reply"], "provider": res["provider"]})


@ai_bp.route("/api/ai/itinerary", methods=["POST"])
def api_ai_itinerary():
    data = request.get_json() or {}
    plan = generate_ai_itinerary(
        destination=data.get("destination", "Manali"),
        duration=data.get("duration", 3),
        travelers=data.get("travelers", 2),
        budget=data.get("budget", 15000),
        travel_style=data.get("travelStyle", "Balanced"),
        prompt=data.get("prompt", "")
    )
    return jsonify({"success": True, "plan": plan})


@ai_bp.route("/api/ai/packing-list", methods=["POST"])
def api_ai_packing_list():
    data = request.get_json() or {}
    checklist = generate_ai_packing_list(
        destination=data.get("destination", "Manali"),
        duration=data.get("duration", 3),
        season=data.get("season", "Pleasant"),
        travel_style=data.get("travelStyle", "Adventure")
    )
    return jsonify({"success": True, "checklist": checklist})
