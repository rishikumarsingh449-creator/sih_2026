"""
Automated Test Suite for TravelMate.
Verifies routes, database seeding, recommendation engine,
itinerary generation, and authentication flows.
"""

import sys
import unittest
from app import create_app
from database.db import get_db, to_object_id
from services.recommendation import get_smart_recommendations, generate_day_wise_itinerary
from services.weather import get_weather


class TravelMateTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config["TESTING"] = True
        cls.client = cls.app.test_client()
        cls.db = get_db()

    def test_01_database_seeding(self):
        """Test that database has been populated with at least 10 destinations, hotels, attractions, etc."""
        dest_count = self.db.destinations.count_documents({})
        hotels_count = self.db.hotels.count_documents({})
        restaurants_count = self.db.restaurants.count_documents({})
        attractions_count = self.db.attractions.count_documents({})
        users_count = self.db.users.count_documents({})

        print(f"[TEST 1] Seed verification:")
        print(f"   Destinations: {dest_count}")
        print(f"   Hotels: {hotels_count}")
        print(f"   Restaurants: {restaurants_count}")
        print(f"   Attractions: {attractions_count}")
        print(f"   Users: {users_count}")

        self.assertGreaterEqual(dest_count, 10, "Should have at least 10 seeded destinations")
        self.assertGreaterEqual(hotels_count, 20, "Should have 20+ seeded hotels")
        self.assertGreaterEqual(restaurants_count, 20, "Should have 20+ seeded restaurants")
        self.assertGreaterEqual(attractions_count, 25, "Should have 25+ seeded attractions")
        self.assertGreaterEqual(users_count, 2, "Should have admin and user accounts")

    def test_02_recommendation_and_itinerary_engine(self):
        """Test rule-based recommendation and day-wise itinerary generation."""
        # 1. Recommendations
        recs = get_smart_recommendations(interests=["Adventure", "Nature"], budget=10000, duration=3, limit=3)
        self.assertTrue(len(recs) > 0, "Should return smart destination recommendations")

        # 2. Itinerary Generation
        dest = self.db.destinations.find_one({"name": "Manali"})
        self.assertIsNotNone(dest, "Manali destination should exist in database")

        plan = generate_day_wise_itinerary(
            destination_id=str(dest["_id"]),
            duration_days=3,
            travelers=2,
            interests=["Nature", "Adventure"],
            total_budget=10000
        )
        self.assertIsNotNone(plan)
        self.assertEqual(len(plan["itinerary_days"]), 3, "Should generate exactly 3 days for 3-day trip")
        self.assertGreater(plan["estimated_total_cost"], 0)
        self.assertGreater(plan["cost_per_person"], 0)
        print(f"[TEST 2] Itinerary generated for {dest['name']}: Total {plan['estimated_total_cost']}, Per Person {plan['cost_per_person']}")

    def test_03_weather_service(self):
        """Test weather service for coordinates or fallback."""
        w = get_weather("Manali", lat=32.2396, lon=77.1887)
        self.assertIn("temperature", w)
        self.assertIn("forecast", w)
        self.assertGreater(len(w["forecast"]), 0)
        print(f"[TEST 3] Weather for Manali: {w['temperature']} deg C, {w['condition']}")

    def test_04_public_routes(self):
        """Test all public pages respond with HTTP 200."""
        routes = [
            "/",
            "/explore",
            "/hotels",
            "/restaurants",
            "/attractions",
            "/weather",
            "/map",
            "/guide",
            "/safety",
            "/green",
            "/about",
            "/contact",
            "/login",
            "/register",
            "/budget",
            "/planner"
        ]
        for route in routes:
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200, f"Route {route} should return HTTP 200")
        print("[TEST 4] All 16 public routes returned HTTP 200 OK")

    def test_05_map_api(self):
        """Test Leaflet map JSON endpoint."""
        resp = self.client.get("/api/map-data")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn("markers", data)
        self.assertGreater(len(data["markers"]), 10)
        print(f"[TEST 5] Map API returned {len(data['markers'])} GeoJSON markers")

    def test_06_auth_flow(self):
        """Test user login, dashboard access, and logout."""
        # 1. Login
        resp = self.client.post("/login", data={
            "email": "rahul@example.com",
            "password": "password123"
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Welcome back", resp.data)

        # 2. Access dashboard
        dash_resp = self.client.get("/dashboard")
        self.assertEqual(dash_resp.status_code, 200)
        self.assertIn(b"Rahul Kumar", dash_resp.data)

        # 3. Logout
        logout_resp = self.client.get("/logout", follow_redirects=True)
        self.assertEqual(logout_resp.status_code, 200)
        print("[TEST 6] Auth flow (Login, Dashboard, Logout) completed successfully")

    def test_07_admin_authorization(self):
        """Test admin dashboard protection and admin access."""
        # Anonymous access should redirect to login
        resp = self.client.get("/admin/")
        self.assertEqual(resp.status_code, 302)

        # Admin login
        self.client.post("/login", data={
            "email": "admin@travelmate.com",
            "password": "admin123"
        }, follow_redirects=True)

        admin_dash = self.client.get("/admin/")
        self.assertEqual(admin_dash.status_code, 200)
        self.assertIn(b"Administrator Control Panel", admin_dash.data)
        print("[TEST 7] Admin authorization and dashboard verified successfully")


if __name__ == "__main__":
    unittest.main()
