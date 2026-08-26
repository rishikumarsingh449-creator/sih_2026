"""
TravelMate – AI Intelligence & Generative Travel Service (Python / Flask)
Supports Google Gemini API with a comprehensive built-in Intelligent Fallback NLP engine.
"""

import os
import json
import requests
from typing import Dict, Any, List

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

DESTINATION_KNOWLEDGE_BASE = {
    "manali": {
        "state": "Himachal Pradesh",
        "bestSeason": "October to June (Snow in Dec-Feb)",
        "vibe": "Snow mountains, adventure, pine forests, cafe culture",
        "topSpots": ["Solang Valley", "Rohtang Pass", "Old Manali Cafes", "Hadimba Temple", "Jogini Waterfall", "Atal Tunnel"],
        "foods": ["Siddu with Ghee", "Trout Fish", "Thukpa & Momos", "Kullu Dham", "Apple Cider"],
        "budgetDaily": 2500,
        "packingMusts": ["Heavy thermal fleece", "Waterproof boots", "UV sunglasses", "Lip balm & moisturizer", "Woolen gloves & beanie"]
    },
    "goa": {
        "state": "Goa",
        "bestSeason": "November to March",
        "vibe": "Sun, golden beaches, water sports, nightlife, Portuguese architecture",
        "topSpots": ["Palolem Beach", "Fort Aguada", "Fontainhas Latin Quarter", "Dudhsagar Falls", "Anjuna Flea Market", "Chapora Fort"],
        "foods": ["Goan Fish Curry Thali", "Pork Vindaloo", "Bebinca", "Prawn Balchão", "Feni & Kokum Soda"],
        "budgetDaily": 2800,
        "packingMusts": ["Breathable cottons", "High SPF 50+ sunscreen", "Swimwear & beach cover-ups", "Dry bag for boat trips", "Flip-flops & shades"]
    },
    "jaipur": {
        "state": "Rajasthan",
        "bestSeason": "October to March",
        "vibe": "Royal palaces, majestic forts, vibrant bazaars, colorful culture",
        "topSpots": ["Amber Fort", "Hawa Mahal", "City Palace", "Nahargarh Fort Sunset Point", "Jantar Mantar", "Bapu Bazaar"],
        "foods": ["Dal Baati Churma", "Pyaaz Kachori at Rawat", "Laal Maas", "Ghevar", "Lassi at Lassiwala"],
        "budgetDaily": 2200,
        "packingMusts": ["Comfortable walking shoes", "Cotton ethnic wear", "Sun hat & shades", "Shawl for evening chill", "Power bank for photography"]
    },
    "kerala": {
        "state": "Kerala",
        "bestSeason": "September to March",
        "vibe": "Serene backwaters, emerald tea gardens, spice plantations, Ayurveda",
        "topSpots": ["Alleppey Houseboats", "Munnar Tea Gardens", "Varkala Cliff Beach", "Fort Kochi Artsy Lanes", "Periyar Wildlife Sanctuary"],
        "foods": ["Kerala Sadya on Banana Leaf", "Appam with Ishtu", "Karimeen Pollichathu", "Malabar Parotta & Beef/Chicken Roast", "Tender Coconut Pudding"],
        "budgetDaily": 2600,
        "packingMusts": ["Light linen clothing", "Mosquito repellent", "Umbrella/rain poncho", "Comfortable sandals", "Herbal skincare"]
    },
    "varanasi": {
        "state": "Uttar Pradesh",
        "bestSeason": "October to March",
        "vibe": "Spiritual awakening, ancient ghats, Ganga Aarti, deep heritage",
        "topSpots": ["Dashashwamedh Ghat Aarti", "Assi Ghat Sunrise", "Kashi Vishwanath Temple", "Sarnath Buddhist Site", "Boat ride at dawn"],
        "foods": ["Banarasi Paan", "Kachori Jalebi", "Blue Lassi", "Malaiyo (Winter sweet)", "Tamatar Chaat"],
        "budgetDaily": 1800,
        "packingMusts": ["Modest respectful clothing", "Easy slip-on footwear", "Hand sanitizer", "Camera with low-light lens", "Cotton scarf"]
    }
}


def call_gemini_api(prompt: str, system_instruction: str = "") -> str:
    """Call Google Gemini REST API."""
    if not GEMINI_API_KEY or "your_" in GEMINI_API_KEY or len(GEMINI_API_KEY) < 10:
        return None
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": (f"[System: {system_instruction}]\n\n" if system_instruction else "") + prompt}]
                }
            ],
            "generationConfig": {
                "temperature": 0.7,
                "topK": 40,
                "topP": 0.95,
                "maxOutputTokens": 2048
            }
        }
        res = requests.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=8)
        if res.status_code == 200:
            data = res.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        print(f"Gemini API warning: {e}")
    return None


def find_dest_key(text: str) -> str:
    if not text:
        return "manali"
    lower = text.lower()
    for k in DESTINATION_KNOWLEDGE_BASE:
        if k in lower:
            return k
    return "manali"


def generate_travel_chat_response(message: str, history: List = None, context: Dict = None, destination: str = "") -> Dict[str, Any]:
    """Generate conversational AI travel response."""
    dest_key = find_dest_key(message) or find_dest_key(destination)
    dest_info = DESTINATION_KNOWLEDGE_BASE.get(dest_key, DESTINATION_KNOWLEDGE_BASE["manali"])
    cap_dest = dest_key.capitalize()

    system_instruction = "You are TravelMate AI, an expert travel copilot. Provide actionable travel advice formatted in clean markdown."
    gemini_res = call_gemini_api(f"User message: {message}\nDestination: {cap_dest}", system_instruction)
    if gemini_res:
        return {"reply": gemini_res, "provider": "gemini-ai"}

    lower = (message or "").lower()
    if "pack" in lower:
        reply = f"### 🎒 AI Smart Packing Guide for **{cap_dest}**\n\n* **🧥 Essential Clothing:** {', '.join(dest_info['packingMusts'][:3])}\n* **👟 Footwear:** Comfortable walking shoes\n* **🧴 Skincare:** SPF 50+ Sunscreen, moisturizer\n* **📱 Gear:** 20,000mAh Power Bank, universal travel adapter."
    elif "budget" in lower or "cost" in lower:
        reply = f"### 💰 AI Budget Breakdown for **{cap_dest}**\n\n* 🏨 **Stay:** ₹1,200 – ₹3,500 / night\n* 🍽️ **Food:** ₹600 – ₹1,200 / day\n* 🛺 **Transit:** ₹400 – ₹1,000 / day\n* **Estimated Total:** ~₹2,500 / person per day."
    else:
        reply = f"### 🌍 TravelMate AI Copilot – **{cap_dest}**\n\n**{cap_dest}** ({dest_info['state']}) is famous for {dest_info['vibe']}.\n\n* **Best Season:** {dest_info['bestSeason']}\n* **Top Sights:** {', '.join(dest_info['topSpots'][:3])}\n* **Must-try Foods:** {', '.join(dest_info['foods'][:3])}"

    return {"reply": reply, "provider": "smart-engine"}


def generate_ai_itinerary(destination="Manali", duration=3, travelers=2, budget=15000, travel_style="Balanced", prompt=""):
    """Generate structured AI day-by-day plan."""
    dest_key = find_dest_key(destination)
    dest_info = DESTINATION_KNOWLEDGE_BASE.get(dest_key, DESTINATION_KNOWLEDGE_BASE["manali"])
    cap_dest = destination.capitalize()
    days = max(1, min(int(duration), 10))
    travelers_num = max(1, int(travelers))

    days_list = []
    for i in range(1, days + 1):
        spot = dest_info["topSpots"][(i - 1) % len(dest_info["topSpots"])]
        food = dest_info["foods"][(i - 1) % len(dest_info["foods"])]
        days_list.append({
            "day_number": i,
            "day_title": f"Day {i} – Exploring {spot}",
            "morning": f"09:00 AM – Visit {spot} and enjoy scenic surroundings.",
            "afternoon": f"02:00 PM – Cultural walk & photography points.",
            "evening": f"07:30 PM – Delicious dinner enjoying {food}.",
            "highlight": spot,
            "recommended_meal": food,
            "estimated_cost": 1500 * travelers_num
        })

    return {
        "trip_title": f"{cap_dest} {travel_style} {days}-Day AI Plan",
        "tagline": f"AI curated holiday for {travelers_num} travelers.",
        "destination": cap_dest,
        "duration_days": days,
        "travelers": travelers_num,
        "days": days_list,
        "cost_breakdown": {
            "stay": 2500 * (days - 1 if days > 1 else 1),
            "food": 1200 * days * travelers_num,
            "activities": 800 * days * travelers_num,
            "transport": 1000 * days,
            "total": budget,
            "per_person": int(budget / travelers_num)
        },
        "ai_insider_tips": ["Start early at 8:30 AM to beat crowds.", "Carry cash for local vendors.", "Dress in layers."],
        "packing_highlights": dest_info["packingMusts"],
        "provider": "smart-engine"
    }


def generate_ai_packing_list(destination="Manali", duration=3, season="Pleasant", travel_style="Adventure"):
    """Generate dynamic categorized packing list."""
    dest_key = find_dest_key(destination)
    dest_info = DESTINATION_KNOWLEDGE_BASE.get(dest_key, DESTINATION_KNOWLEDGE_BASE["manali"])
    cap_dest = destination.capitalize()

    return {
        "destination": cap_dest,
        "climate_summary": f"{cap_dest} is known for {dest_info['vibe']}.",
        "categories": [
            {
                "name": "Essentials & Documents",
                "icon": "bi-card-checklist",
                "items": [
                    {"name": "Govt Photo ID / Aadhaar", "essential": True, "tip": "Keep digital backup"},
                    {"name": "Booking vouchers & tickets", "essential": True, "tip": "Save offline PDFs"}
                ]
            },
            {
                "name": "Clothing & Footwear",
                "icon": "bi-bag",
                "items": [
                    {"name": f"{duration + 1}x Breathable Outfits", "essential": True, "tip": "Comfortable fabrics"},
                    {"name": dest_info["packingMusts"][0], "essential": True, "tip": "For cold evenings"}
                ]
            },
            {
                "name": "Gadgets & Toiletries",
                "icon": "bi-phone",
                "items": [
                    {"name": "Power Bank 20,000mAh", "essential": True, "tip": "GPS drains battery"},
                    {"name": "Sunscreen SPF 50+", "essential": True, "tip": "UV protection"}
                ]
            }
        ],
        "pro_packing_tips": ["Roll clothes to maximize luggage room.", "Keep critical meds in hand luggage."],
        "provider": "smart-engine"
    }
