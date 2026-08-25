# 🌍 TravelMate – Smart Travel & Tourism Planner (JavaScript / Node.js)

**TravelMate** is an all-in-one smart travel planning web application built in **JavaScript (Node.js, Express.js, EJS, and MongoDB Atlas)** for the 3rd Year College Hackathon (Student Innovation / Software Category).

---

## ✨ Key Features & Capabilities

- 🏔️ **Destinations Explorer:** Search and filter by category (Adventure, Nature, Historical, Beach, etc.), max budget, ratings, and eco-scores.
- 🪄 **Smart Day-Wise Itinerary Generator:** Rule-based recommendation engine generating realistic morning/afternoon/evening schedules with activity entry fees, stay, and dining suggestions.
- 💰 **Interactive Budget Calculator:** Real-time expense breakdown (Transport, Hotel, Food, Activities, Shopping, Buffer) with per-person splits and matching destinations.
- 🏨 **Stays & Accommodations:** Filter hotels, resorts, hostels, and homestays with ratings, pricing, and amenities.
- 🍽️ **Local Food & Cafes:** Discover regional culinary delicacies, famous diners, and authentic street food.
- 📸 **Tourist Attractions:** View entry fees, timings, photography spots, and descriptions.
- ⛅ **Live Weather Checker:** Real-time temperature, condition, humidity, 5-day forecast, and smart packing checklists via Open-Meteo.
- 🗺️ **Interactive Leaflet Map:** Dynamic map rendering interactive markers for all destinations, hotels, food spots, and attractions.
- 👤 **User Authentication & Dashboard:** Secure sign-up/login with bcrypt password hashing, session management, trip history, and wishlist.
- 🛡️ **Administrator Control Panel:** Full CRUD management for Destinations, Hotels, Restaurants, Attractions, Users, and Reviews.

---

## 🏗️ JavaScript Project Architecture

```text
TravelMate/
├── server.js                   # Express application entrypoint
├── package.json                # Dependencies (express, mongodb, ejs, bcryptjs, etc.)
├── .env                        # MongoDB Atlas URI & session secrets
├── run_node.bat                # 1-Click launcher for Windows
│
├── config/
│   └── db.js                   # MongoDB Atlas connection manager (Native driver & retry)
│
├── database/
│   └── seed_data.js            # Seeder for 10 destinations, hotels, food, reviews, demo users
│
├── services/
│   ├── recommendation.js       # Rule-based heuristic recommendation & itinerary engine
│   └── weather.js              # Live Open-Meteo weather forecasting service
│
├── routes/
│   ├── auth.js                 # Login, Register, Profile, Dashboard
│   ├── main.js                 # Home, About, Contact, Guide, Safety, Green
│   ├── destinations.js         # Explore, Details, Hotels, Food, Map API
│   ├── trips.js                # Planner, Budget Calculator, Wishlist, Saved Trips
│   ├── reviews.js              # User reviews & rating recalculation
│   └── admin.js                # Admin dashboard & full CRUD management
│
├── views/                      # EJS templates (Bootstrap 5 modern UI)
│   ├── layout.ejs              # Master responsive base layout
│   ├── index.ejs, explore.ejs, destination.ejs, planner.ejs, budget.ejs, ...
│   └── admin/                  # Admin management templates
│
└── public/ (and static/)       # CSS, client-side JS, images
    ├── css/style.css
    └── js/
        ├── script.js           # Real-time budget calculator & AJAX wishlist
        └── map.js              # Leaflet.js interactive map engine
```

---

## 🚀 How to Run the JavaScript Version

### Prerequisites:
Install **Node.js** (v18 or higher recommended) from [nodejs.org](https://nodejs.org) or via terminal:
```powershell
winget install OpenJS.NodeJS.LTS
```

### Installation & Startup:
1. Open terminal in the project directory:
   ```powershell
   cd C:\Users\ACER\.gemini\antigravity\scratch\TravelMate
   ```
2. Install npm dependencies:
   ```powershell
   npm install
   ```
3. (Optional) Run database seeder to verify Atlas data:
   ```powershell
   npm run seed
   ```
4. Start the Express server:
   ```powershell
   npm start
   ```
   *(Or simply double-click `run_node.bat`)*

5. Open your browser and navigate to:
   ```text
   http://127.0.0.1:5000
   ```

---

## 🔑 Demo Hackathon Accounts

| Role | Email | Password |
| :--- | :--- | :--- |
| **Administrator** | `admin@travelmate.com` | `admin123` |
| **Demo User** | `rahul@example.com` | `password123` |
