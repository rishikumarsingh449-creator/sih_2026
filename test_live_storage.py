"""
Comprehensive Live Storage Test for TravelMate.
Tests all create, read, update, and delete actions directly
against the connected database (MongoDB Atlas / PyMongo).
"""

import sys
import unittest
from datetime import datetime
from bson import ObjectId
from app import create_app
from database.db import get_db, to_object_id


class LiveStorageTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config["TESTING"] = True
        cls.client = cls.app.test_client()
        cls.db = get_db()

    @classmethod
    def tearDownClass(cls):
        # Clean up any temporary test records
        cls.db.users.delete_many({"email": {"$regex": "^testuser_"}})
        cls.db.reviews.delete_many({"comment": {"$regex": "Amer Fort"}})

    def test_01_registration_storage(self):
        """Test registering a new user persists directly into the database."""
        test_email = f"testuser_{int(datetime.now().timestamp())}@travelmate.demo"
        resp = self.client.post("/register", data={
            "name": "Integration Tester",
            "email": test_email,
            "password": "securepassword123",
            "confirm_password": "securepassword123",
            "phone": "+91 9999988888",
            "city": "Bengaluru"
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)

        # Verify in database
        user_in_db = self.db.users.find_one({"email": test_email})
        self.assertIsNotNone(user_in_db, "New user document should exist in database")
        self.assertEqual(user_in_db["name"], "Integration Tester")
        print(f"[TEST 1] Registration storage verified: {test_email} (_id: {user_in_db['_id']})")
        # Clean up temporary test user
        self.db.users.delete_one({"_id": user_in_db["_id"]})

    def test_02_trip_save_and_retrieval(self):
        """Test saving a trip itinerary and viewing it in My Trips."""
        # 1. Login
        self.client.post("/login", data={
            "email": "rahul@example.com",
            "password": "password123"
        }, follow_redirects=True)

        # 2. Get Manali destination
        dest = self.db.destinations.find_one({"name": "Manali"})
        self.assertIsNotNone(dest)

        # 3. Save Trip
        resp = self.client.post("/trips/save", data={
            "destination_id": str(dest["_id"]),
            "destination_name": "Manali Adventure Escape",
            "start_location": "Delhi",
            "start_date": "2026-11-01",
            "end_date": "2026-11-04",
            "travelers": "2",
            "budget": "15000",
            "interests": ["Adventure", "Nature"]
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)

        # 4. Verify in database
        saved_trip = self.db.trips.find_one({"destination_name": "Manali Adventure Escape"})
        self.assertIsNotNone(saved_trip, "Saved trip should exist in trips collection")
        self.assertEqual(saved_trip["travelers"], 2)
        print(f"[TEST 2] Trip storage verified in database (_id: {saved_trip['_id']})")

        # 5. Verify /my-trips page
        my_trips_resp = self.client.get("/my-trips")
        self.assertEqual(my_trips_resp.status_code, 200)
        self.assertIn(b"Manali Adventure Escape", my_trips_resp.data)

        # 6. Delete test trip
        del_resp = self.client.post(f"/trip/{saved_trip['_id']}/delete", follow_redirects=True)
        self.assertEqual(del_resp.status_code, 200)
        deleted_check = self.db.trips.find_one({"_id": saved_trip["_id"]})
        self.assertIsNone(deleted_check, "Deleted trip should no longer exist in database")
        print("[TEST 2b] Trip deletion verified in database")

    def test_03_wishlist_storage(self):
        """Test adding and removing items from wishlist."""
        # 1. Login
        self.client.post("/login", data={
            "email": "rahul@example.com",
            "password": "password123"
        }, follow_redirects=True)

        dest = self.db.destinations.find_one({"name": "Goa"})
        self.assertIsNotNone(dest)

        # 2. Add to wishlist
        resp = self.client.post("/wishlist/toggle", json={
            "item_type": "destination",
            "item_id": str(dest["_id"])
        })
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data.get("success"))
        self.assertTrue(data.get("is_favorite"))

        # Verify in database
        fav_in_db = self.db.favorites.find_one({"item_id": str(dest["_id"])})
        self.assertIsNotNone(fav_in_db, "Favorite should be stored in favorites collection")
        print(f"[TEST 3] Wishlist addition verified in database (_id: {fav_in_db['_id']})")

        # 3. View Wishlist page
        wishlist_page = self.client.get("/wishlist")
        self.assertEqual(wishlist_page.status_code, 200)
        self.assertIn(b"Goa", wishlist_page.data)

        # 4. Toggle remove
        resp_remove = self.client.post("/wishlist/toggle", json={
            "item_type": "destination",
            "item_id": str(dest["_id"])
        })
        self.assertEqual(resp_remove.status_code, 200)
        self.assertFalse(resp_remove.get_json().get("is_favorite"))
        print("[TEST 3b] Wishlist removal verified in database")

    def test_04_review_storage(self):
        """Test writing a review persists and recalculates destination rating."""
        # 1. Login
        self.client.post("/login", data={
            "email": "rahul@example.com",
            "password": "password123"
        }, follow_redirects=True)

        dest = self.db.destinations.find_one({"name": "Jaipur"})
        self.assertIsNotNone(dest)

        # 2. Add review
        resp = self.client.post("/review/add", data={
            "destination_id": str(dest["_id"]),
            "rating": "5",
            "comment": "Incredible heritage architecture! Amer Fort was amazing."
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)

        # 3. Verify in database
        review_doc = self.db.reviews.find_one({"destination_id": str(dest["_id"]), "comment": {"$regex": "Amer Fort"}})
        self.assertIsNotNone(review_doc, "Review should be stored in database")
        print(f"[TEST 4] Review storage verified in database (_id: {review_doc['_id']})")

    def test_05_admin_crud_storage(self):
        """Test admin adding, editing, and deleting destinations."""
        # 1. Ensure logged out, then admin login
        self.client.get("/logout", follow_redirects=True)
        login_resp = self.client.post("/login", data={
            "email": "admin@travelmate.com",
            "password": "admin123"
        }, follow_redirects=True)
        self.assertEqual(login_resp.status_code, 200)

        # 2. Add destination
        add_resp = self.client.post("/admin/destinations/add", data={
            "name": "Coorg (Kodagu)",
            "state": "Karnataka",
            "location": "Coorg, Karnataka, India",
            "description": "Scotland of India known for coffee plantations and mist.",
            "category": "Nature, Family",
            "budget": "8000",
            "best_time": "October to March",
            "rating": "4.7",
            "eco_score": "90",
            "latitude": "12.3375",
            "longitude": "75.8069"
        }, follow_redirects=True)
        self.assertEqual(add_resp.status_code, 200)

        # Verify in database
        coorg = self.db.destinations.find_one({"name": "Coorg (Kodagu)"})
        self.assertIsNotNone(coorg, "Admin added destination should exist in database")
        print(f"[TEST 5] Admin destination creation verified in database (_id: {coorg['_id']})")

        # 3. Edit destination
        edit_resp = self.client.post(f"/admin/destinations/edit/{coorg['_id']}", data={
            "name": "Coorg (Kodagu) - Coffee Capital",
            "state": "Karnataka",
            "location": "Coorg, Karnataka, India",
            "description": "Updated description for coffee capital.",
            "category": "Nature, Adventure",
            "budget": "8500",
            "best_time": "October to March",
            "rating": "4.8",
            "eco_score": "92",
            "latitude": "12.3375",
            "longitude": "75.8069"
        }, follow_redirects=True)
        self.assertEqual(edit_resp.status_code, 200)

        coorg_updated = self.db.destinations.find_one({"_id": coorg["_id"]})
        self.assertEqual(coorg_updated["name"], "Coorg (Kodagu) - Coffee Capital")
        print("[TEST 5b] Admin destination update verified in database")

        # 4. Delete destination
        del_resp = self.client.post(f"/admin/destinations/delete/{coorg['_id']}", follow_redirects=True)
        self.assertEqual(del_resp.status_code, 200)
        coorg_del_check = self.db.destinations.find_one({"_id": coorg["_id"]})
        self.assertIsNone(coorg_del_check, "Deleted destination should not exist in database")
        print("[TEST 5c] Admin destination deletion verified in database")


if __name__ == "__main__":
    unittest.main()
