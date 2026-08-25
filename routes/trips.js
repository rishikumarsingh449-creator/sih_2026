/**
 * Trip Planner, Itinerary Generator, Budget Calculator & Wishlist Routes (JavaScript / Express)
 */

const express = require("express");
const router = express.Router();
const { getDb, toObjectId } = require("../config/db");
const { generateDayWiseItinerary } = require("../services/recommendation");
const { isAuthenticated } = require("./auth");

// GET & POST /planner
router.get("/planner", async (req, res) => {
  try {
    const db = getDb();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();

    const selectedDestId = req.query.destination_id || "";
    let generatedPlan = null;

    if (selectedDestId) {
      generatedPlan = await generateDayWiseItinerary(
        selectedDestId,
        Number(req.query.duration || 3),
        Number(req.query.travelers || 2),
        req.query.interests ? req.query.interests.split(",") : [],
        Number(req.query.budget || 10000)
      );
    }

    res.render("planner", {
      destinations,
      selected_dest_id: selectedDestId,
      plan: generatedPlan,
      form_data: {
        destination_id: selectedDestId,
        start_location: req.query.start_location || "Home",
        start_date: req.query.start_date || "",
        end_date: req.query.end_date || "",
        travelers: req.query.travelers || 2,
        budget: req.query.budget || 12000,
        interests: req.query.interests ? req.query.interests.split(",") : ["Nature", "Adventure"]
      }
    });
  } catch (err) {
    res.render("planner", { destinations: [], selected_dest_id: "", plan: null, form_data: {} });
  }
});

router.post("/planner", async (req, res) => {
  try {
    const db = getDb();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();

    const { destination_id, start_location, start_date, end_date, travelers, budget } = req.body;
    let rawInterests = req.body.interests || [];
    if (typeof rawInterests === "string") rawInterests = [rawInterests];

    let durationDays = 3;
    if (start_date && end_date) {
      try {
        const d1 = new Date(start_date);
        const d2 = new Date(end_date);
        const diffTime = Math.abs(d2 - d1);
        durationDays = Math.max(1, Math.ceil(diffTime / (1000 * 60 * 60 * 24)) + 1);
      } catch (e) {
        durationDays = 3;
      }
    }

    let plan = null;
    if (destination_id) {
      plan = await generateDayWiseItinerary(
        destination_id,
        durationDays,
        Number(travelers || 2),
        rawInterests,
        Number(budget || 10000)
      );
    }

    res.render("planner", {
      destinations,
      selected_dest_id: destination_id || "",
      plan,
      form_data: {
        destination_id: destination_id || "",
        start_location: start_location || "Home",
        start_date: start_date || "",
        end_date: end_date || "",
        travelers: travelers || 2,
        budget: budget || 12000,
        interests: rawInterests
      }
    });
  } catch (err) {
    console.error("Planner POST error:", err);
    res.redirect("/planner");
  }
});

// POST /trips/save
router.post("/trips/save", isAuthenticated, async (req, res) => {
  try {
    const db = getDb();
    const userId = req.session.userId;
    const { destination_id, destination_name, start_location, start_date, end_date, travelers, budget, itinerary_json } = req.body;

    let interests = req.body.interests || [];
    if (typeof interests === "string") interests = interests.split(",");

    let itineraryData = [];
    if (itinerary_json) {
      try {
        itineraryData = JSON.parse(itinerary_json);
      } catch (e) {
        itineraryData = [];
      }
    }

    if (!itineraryData.length && destination_id) {
      let daysCount = 3;
      if (start_date && end_date) {
        try {
          const d1 = new Date(start_date);
          const d2 = new Date(end_date);
          daysCount = Math.max(1, Math.ceil(Math.abs(d2 - d1) / (1000 * 60 * 60 * 24)) + 1);
        } catch (e) {
          daysCount = 3;
        }
      }
      const plan = await generateDayWiseItinerary(destination_id, daysCount, Number(travelers || 2), interests, Number(budget || 10000));
      if (plan) itineraryData = plan.itinerary_days || [];
    }

    const tripDoc = {
      user_id: userId,
      destination_id: String(destination_id || ""),
      destination_name: destination_name || "Dream Trip",
      start_location: start_location || "Home",
      start_date: start_date || "",
      end_date: end_date || "",
      travelers: Number(travelers || 2),
      budget: Number(budget || 10000),
      interests: interests.map((i) => i.trim()).filter(Boolean),
      itinerary: itineraryData,
      status: "planned",
      created_at: new Date().toISOString().replace("T", " ").substring(0, 16)
    };

    const result = await db.collection("trips").insertOne(tripDoc);
    req.flash("success", `🎉 Trip to ${tripDoc.destination_name} has been successfully saved to your account!`);
    res.redirect(`/trip/${result.insertedId}`);
  } catch (err) {
    console.error("Save trip error:", err);
    req.flash("danger", "Could not save trip.");
    res.redirect("/planner");
  }
});

// GET /my-trips
router.get("/my-trips", isAuthenticated, async (req, res) => {
  try {
    const db = getDb();
    const userId = req.session.userId;
    const userMatch = { $or: [{ user_id: userId }, { user_id: toObjectId(userId) }] };

    const tripsList = await db.collection("trips").find(userMatch).sort({ _id: -1 }).toArray();
    const destinations = await db.collection("destinations").find().toArray();
    const destMap = {};
    destinations.forEach((d) => {
      destMap[String(d._id)] = d;
    });

    tripsList.forEach((t) => {
      const destObj = destMap[String(t.destination_id)];
      t.dest_image = destObj ? destObj.image : "https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=600&q=80";
      t.dest_location = destObj ? destObj.location : "India";
    });

    res.render("trips", { trips: tripsList });
  } catch (err) {
    res.render("trips", { trips: [] });
  }
});

// GET /trip/:id
router.get("/trip/:id", isAuthenticated, async (req, res) => {
  try {
    const db = getDb();
    const userId = req.session.userId;
    const trip = await db.collection("trips").findOne({ _id: toObjectId(req.params.id) });

    if (!trip) {
      req.flash("danger", "Trip not found.");
      return res.redirect("/my-trips");
    }

    if (String(trip.user_id) !== String(userId) && req.session.role !== "admin") {
      req.flash("danger", "Unauthorized access to this trip.");
      return res.redirect("/my-trips");
    }

    const dest = await db.collection("destinations").findOne({ _id: toObjectId(trip.destination_id) });

    res.render("trip_detail", { trip, destination: dest });
  } catch (err) {
    res.redirect("/my-trips");
  }
});

// POST /trip/:id/delete
router.post("/trip/:id/delete", isAuthenticated, async (req, res) => {
  try {
    const db = getDb();
    const userId = req.session.userId;
    const trip = await db.collection("trips").findOne({ _id: toObjectId(req.params.id) });

    if (trip) {
      if (String(trip.user_id) === String(userId) || req.session.role === "admin") {
        await db.collection("trips").deleteOne({ _id: toObjectId(req.params.id) });
        req.flash("info", "Trip has been deleted.");
      } else {
        req.flash("danger", "You do not have permission to delete this trip.");
      }
    } else {
      req.flash("warning", "Trip not found.");
    }
    res.redirect("/my-trips");
  } catch (err) {
    res.redirect("/my-trips");
  }
});

// GET & POST /budget
router.get("/budget", async (req, res) => {
  try {
    const db = getDb();
    const transportation = 2500;
    const hotel = 4000;
    const food = 2000;
    const activities = 1500;
    const shopping = 1000;
    const other = 500;
    const travelers = 2;

    const totalCost = transportation + hotel + food + activities + shopping + other;
    const perPerson = Math.round(totalCost / travelers);

    const breakdown = {
      transportation,
      hotel,
      food,
      activities,
      shopping,
      other,
      total: totalCost,
      per_person: perPerson,
      travelers
    };

    let suitableDestinations = await db.collection("destinations").find({ budget: { $lte: totalCost } }).limit(4).toArray();
    if (!suitableDestinations.length) {
      suitableDestinations = await db.collection("destinations").find().sort({ budget: 1 }).limit(4).toArray();
    }

    res.render("budget", { breakdown, suitable_destinations: suitableDestinations });
  } catch (err) {
    res.render("budget", { breakdown: {}, suitable_destinations: [] });
  }
});

router.post("/budget", async (req, res) => {
  try {
    const db = getDb();
    const transportation = Number(req.body.transportation) || 2500;
    const hotel = Number(req.body.hotel) || 4000;
    const food = Number(req.body.food) || 2000;
    const activities = Number(req.body.activities) || 1500;
    const shopping = Number(req.body.shopping) || 1000;
    const other = Number(req.body.other) || 500;
    const travelers = Math.max(1, Number(req.body.travelers) || 2);

    const totalCost = transportation + hotel + food + activities + shopping + other;
    const perPerson = Math.round(totalCost / travelers);

    const breakdown = {
      transportation,
      hotel,
      food,
      activities,
      shopping,
      other,
      total: totalCost,
      per_person: perPerson,
      travelers
    };

    let suitableDestinations = await db.collection("destinations").find({ budget: { $lte: totalCost } }).limit(4).toArray();
    if (!suitableDestinations.length) {
      suitableDestinations = await db.collection("destinations").find().sort({ budget: 1 }).limit(4).toArray();
    }

    res.render("budget", { breakdown, suitable_destinations: suitableDestinations });
  } catch (err) {
    res.redirect("/budget");
  }
});

// GET /wishlist
router.get("/wishlist", isAuthenticated, async (req, res) => {
  try {
    const db = getDb();
    const userId = req.session.userId;
    const userMatch = { $or: [{ user_id: userId }, { user_id: toObjectId(userId) }] };

    const favorites = await db.collection("favorites").find(userMatch).toArray();

    const destIds = favorites.filter((f) => f.item_type === "destination").map((f) => toObjectId(f.item_id));
    const destStrIds = favorites.filter((f) => f.item_type === "destination").map((f) => String(f.item_id));

    const hotelIds = favorites.filter((f) => f.item_type === "hotel").map((f) => toObjectId(f.item_id));
    const hotelStrIds = favorites.filter((f) => f.item_type === "hotel").map((f) => String(f.item_id));

    const restIds = favorites.filter((f) => f.item_type === "restaurant").map((f) => toObjectId(f.item_id));
    const restStrIds = favorites.filter((f) => f.item_type === "restaurant").map((f) => String(f.item_id));

    const favDestinations = (destIds.length || destStrIds.length)
      ? await db.collection("destinations").find({ _id: { $in: [...destIds, ...destStrIds] } }).toArray()
      : [];

    const favHotels = (hotelIds.length || hotelStrIds.length)
      ? await db.collection("hotels").find({ _id: { $in: [...hotelIds, ...hotelStrIds] } }).toArray()
      : [];

    const favRestaurants = (restIds.length || restStrIds.length)
      ? await db.collection("restaurants").find({ _id: { $in: [...restIds, ...restStrIds] } }).toArray()
      : [];

    res.render("wishlist", {
      destinations: favDestinations,
      hotels: favHotels,
      restaurants: favRestaurants,
      total_items: favorites.length
    });
  } catch (err) {
    res.render("wishlist", { destinations: [], hotels: [], restaurants: [], total_items: 0 });
  }
});

// POST /wishlist/toggle
router.post("/wishlist/toggle", async (req, res) => {
  try {
    if (!req.session || !req.session.userId) {
      return res.status(401).json({ success: false, message: "Please log in to save to wishlist.", require_login: true });
    }

    const db = getDb();
    const userId = req.session.userId;
    const body = req.body || {};
    const itemType = body.item_type || "destination";
    const itemId = String(body.item_id || "");

    if (!itemId) {
      return res.status(400).json({ success: false, message: "Invalid item ID" });
    }

    const existing = await db.collection("favorites").findOne({
      $or: [{ user_id: userId }, { user_id: toObjectId(userId) }],
      item_type: itemType,
      item_id: { $in: [itemId, toObjectId(itemId)] }
    });

    let isFavorite = false;
    let message = "";

    if (existing) {
      await db.collection("favorites").deleteOne({ _id: existing._id });
      isFavorite = false;
      message = "Removed from your wishlist.";
    } else {
      await db.collection("favorites").insertOne({
        user_id: userId,
        item_type: itemType,
        item_id: itemId,
        created_at: new Date().toISOString().split("T")[0]
      });
      isFavorite = true;
      message = "Saved to your wishlist!";
    }

    if (req.xhr || req.headers.accept?.indexOf("json") > -1) {
      return res.json({ success: true, is_favorite: isFavorite, message });
    }

    req.flash("success", message);
    return res.redirect(req.get("referer") || "/wishlist");
  } catch (err) {
    res.status(500).json({ success: false, message: "Server error" });
  }
});

module.exports = router;
