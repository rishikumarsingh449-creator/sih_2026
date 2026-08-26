# 🌍 TravelMate – AI-Powered Smart Travel & Tourism Planner

**TravelMate** is an all-in-one smart travel planning web application built in **JavaScript (Node.js, Express.js, EJS, and MongoDB Atlas)** and **Python (Flask)** featuring a 24/7 **AI Travel Copilot & Generative Itinerary Engine**.

---

## ✨ Key Features & Capabilities

- 🤖 **Omnipresent AI Travel Copilot:** 24/7 interactive floating assistant & full-screen advisor (`/ai-assistant`) answering questions about destinations, food, packing, budgets, and itineraries.
- 🪄 **Generative AI Smart Planner:** Dual planning modes: Natural language AI itinerary generation (`/planner`) and deterministic rule-based planning with direct persistence to user accounts.
- 🎒 **AI Dynamic Packing Assistant:** Personalized, weather-ready packing checklist generator (`/ai-packing`) tailored to destination climate, season, duration, and travel style.
- 🔍 **AI Destination Intelligence:** Instant AI insights, traveler sentiment analysis, and secret local tips on destination detail pages.
- 🏔️ **Destinations Explorer:** Search and filter by category (Adventure, Nature, Historical, Beach, etc.), max budget, ratings, and eco-scores.
- 💰 **Interactive Budget Calculator:** Real-time expense breakdown (Transport, Hotel, Food, Activities, Shopping, Buffer) with per-person splits and matching destinations.
- 🏨 **Stays & Accommodations:** Filter hotels, resorts, hostels, and homestays with ratings, pricing, and amenities.
- 🍽️ **Local Food & Cafes:** Discover regional culinary delicacies, famous diners, and authentic street food.
- 📸 **Tourist Attractions:** View entry fees, timings, photography spots, and descriptions.
- ⛅ **Live Weather Checker:** Real-time temperature, condition, humidity, 5-day forecast, and smart packing checklists via Open-Meteo.
- 🗺️ **Interactive Leaflet Map:** Dynamic map rendering interactive markers for all destinations, hotels, food spots, and attractions.
- 👤 **User Authentication & Dashboard:** Secure sign-up/login with bcrypt password hashing, session management, trip history, and wishlist.
- 🛡️ **Administrator Control Panel:** Full CRUD management for Destinations, Hotels, Restaurants, Attractions, Users, and Reviews.

---

## 🏗️ Project Architecture

```text
TravelMate/
├── server.js                   # Express application entrypoint
├── app.py                      # Flask application entrypoint (Python parity)
├── package.json                # Dependencies (express, mongodb, ejs, bcryptjs, etc.)
├── .env                        # MongoDB Atlas URI, Gemini API key & session secrets
├── run_node.bat                # 1-Click launcher for Node.js
├── run_app.bat                 # 1-Click launcher for Python Flask
│
├── config/
│   └── db.js                   # MongoDB Atlas connection manager
│
├── database/
│   ├── seed_data.js            # Seeder for destinations, hotels, food, reviews, demo users
│   └── db.py / seed_data.py    # Python database handlers
│
├── services/
│   ├── ai.js / ai.py           # Gemini API & Intelligent Fallback AI Engine
│   ├── recommendation.js       # Rule-based heuristic recommendation engine
│   └── weather.js              # Live Open-Meteo weather forecasting service
│
├── routes/
│   ├── ai.js / ai.py           # AI Copilot chat, AI itinerary, packing checklist APIs
│   ├── auth.js / auth.py       # Login, Register, Profile, Dashboard
│   ├── main.js / main.py       # Home, About, Contact, Guide, Safety, Green
│   ├── destinations.js         # Explore, Details, Hotels, Food, Map API
│   ├── trips.js / trips.py     # Planner, Budget Calculator, Wishlist, Saved Trips
│   ├── reviews.js              # User reviews & rating recalculation
│   └── admin.js                # Admin dashboard & full CRUD management
│
├── views/                      # EJS templates (Bootstrap 5 modern UI)
│   ├── layout.ejs              # Master responsive base layout with AI Floating Widget
│   ├── ai_assistant.ejs        # Dedicated AI Travel Copilot & Advisor view
│   ├── ai_packing.ejs          # Dynamic AI Packing checklist view
│   ├── index.ejs, explore.ejs, destination.ejs, planner.ejs, budget.ejs, ...
│   └── admin/                  # Admin management templates
│
├── templates/                  # Jinja2 HTML templates for Flask parity
│   ├── base.html, ai_assistant.html, ai_packing.html, index.html, ...
│
└── public/ (and static/)       # CSS, client-side JS, images
    ├── css/style.css           # Custom styles & AI glow/widget animations
    └── js/
        ├── ai-copilot.js       # Global floating AI Copilot widget controller
        ├── script.js           # Real-time budget calculator & AJAX wishlist
        └── map.js              # Leaflet.js interactive map engine
```

---

## 🚀 How to Run

### Option 1: Node.js (Recommended)
```powershell
cd C:\Users\ACER\.gemini\antigravity\scratch\TravelMate
npm install
npm start
```
*(Or double-click `run_node.bat`)*

Open your browser at `http://127.0.0.1:5000`

### Option 2: Python (Flask)
```powershell
python app.py
```
*(Or double-click `run_app.bat`)*

---

## 🔑 Demo Hackathon Accounts

| Role | Email | Password |
| :--- | :--- | :--- |
| **Administrator** | `admin@travelmate.com` | `admin123` |
| **Demo User** | `rahul@example.com` | `password123` |
