/**
 * Destinations, Attractions, Hotels, Restaurants & Map Routes (JavaScript / Express)
 */

const express = require("express");
const router = express.Router();
const { getDb, toObjectId } = require("../config/db");
const { getSmartRecommendations } = require("../services/recommendation");
const { getWeather } = require("../services/weather");

// GET /explore
router.get("/explore", async (req, res) => {
  try {
    const db = getDb();
    const { q, category, budget_max, rating_min, sort } = req.query;

    let filter = {};

    // Search query
    if (q && q.trim()) {
      const regex = { $regex: q.trim(), $options: "i" };
      filter["$or"] = [{ name: regex }, { location: regex }, { state: regex }, { description: regex }];
    }

    // Category filter
    if (category && category !== "All") {
      filter["category"] = { $regex: category, $options: "i" };
    }

    // Budget max
    if (budget_max) {
      filter["budget"] = { $lte: Number(budget_max) };
    }

    // Rating min
    if (rating_min) {
      filter["rating"] = { $gte: Number(rating_min) };
    }

    // Sorting
    let sortOption = { rating: -1 };
    if (sort === "budget_asc") sortOption = { budget: 1 };
    else if (sort === "budget_desc") sortOption = { budget: -1 };
    else if (sort === "eco") sortOption = { eco_score: -1 };
    else if (sort === "name") sortOption = { name: 1 };

    const destinations = await db.collection("destinations").find(filter).sort(sortOption).toArray();

    // Fetch user's wishlist IDs
    let wishlistDestIds = [];
    if (req.session && req.session.userId) {
      const favs = await db.collection("favorites").find({
        $or: [{ user_id: req.session.userId }, { user_id: toObjectId(req.session.userId) }],
        item_type: "destination"
      }).toArray();
      wishlistDestIds = favs.map((f) => String(f.item_id));
    }

    const allCategories = ["All", "Adventure", "Nature", "Historical", "Beach", "Religious", "Family", "Food", "Shopping"];

    res.render("explore", {
      destinations,
      query: q || "",
      selected_category: category || "All",
      budget_max: budget_max || "",
      rating_min: rating_min || "",
      sort_by: sort || "popular",
      categories: allCategories,
      wishlist_dest_ids: wishlistDestIds,
      total_count: destinations.length
    });
  } catch (err) {
    console.error("Explore error:", err);
    res.render("explore", {
      destinations: [],
      query: "",
      selected_category: "All",
      budget_max: "",
      rating_min: "",
      sort_by: "popular",
      categories: [],
      wishlist_dest_ids: [],
      total_count: 0
    });
  }
});

// GET /destination/:id
router.get("/destination/:id", async (req, res) => {
  try {
    const db = getDb();
    const dest = await db.collection("destinations").findOne({ _id: toObjectId(req.params.id) });
    if (!dest) {
      return res.status(404).render("404", { message: "Destination not found" });
    }

    const destIdStr = String(dest._id);
    const destIdMatch = { $in: [destIdStr, toObjectId(destIdStr)] };

    const attractions = await db.collection("attractions").find({ destination_id: destIdMatch }).toArray();
    const hotels = await db.collection("hotels").find({ destination_id: destIdMatch }).toArray();
    const restaurants = await db.collection("restaurants").find({ destination_id: destIdMatch }).toArray();
    const reviews = await db.collection("reviews").find({ destination_id: destIdMatch }).sort({ _id: -1 }).toArray();

    const weather = await getWeather(dest.name, dest.latitude, dest.longitude);

    const recommendedDestinations = await getSmartRecommendations({
      interests: Array.isArray(dest.category) ? dest.category : (dest.category || "").split(","),
      budget: dest.budget,
      currentDestId: dest._id,
      limit: 3
    });

    let isInWishlist = false;
    if (req.session && req.session.userId) {
      const fav = await db.collection("favorites").findOne({
        $or: [{ user_id: req.session.userId }, { user_id: toObjectId(req.session.userId) }],
        item_type: "destination",
        item_id: { $in: [destIdStr, toObjectId(destIdStr)] }
      });
      isInWishlist = fav !== null;
    }

    res.render("destination", {
      destination: dest,
      attractions,
      hotels,
      restaurants,
      reviews,
      weather,
      recommendations: recommendedDestinations,
      is_in_wishlist: isInWishlist
    });
  } catch (err) {
    console.error("Destination detail error:", err);
    res.status(404).render("404", { message: "Destination not found" });
  }
});

// GET /hotels
router.get("/hotels", async (req, res) => {
  try {
    const db = getDb();
    const { destination_id, hotel_type } = req.query;

    let filter = {};
    if (destination_id) {
      filter["destination_id"] = { $in: [String(destination_id), toObjectId(destination_id)] };
    }
    if (hotel_type && hotel_type !== "All") {
      filter["type"] = { $regex: hotel_type, $options: "i" };
    }

    const hotels = await db.collection("hotels").find(filter).sort({ rating: -1 }).toArray();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();

    const destMap = {};
    destinations.forEach((d) => {
      destMap[String(d._id)] = d.name;
    });

    hotels.forEach((h) => {
      h.destination_name = destMap[String(h.destination_id)] || "India";
    });

    res.render("hotels", {
      hotels,
      destinations,
      selected_dest: destination_id || "",
      selected_type: hotel_type || "All"
    });
  } catch (err) {
    res.render("hotels", { hotels: [], destinations: [], selected_dest: "", selected_type: "All" });
  }
});

// GET /restaurants
router.get("/restaurants", async (req, res) => {
  try {
    const db = getDb();
    const { destination_id, cuisine } = req.query;

    let filter = {};
    if (destination_id) {
      filter["destination_id"] = { $in: [String(destination_id), toObjectId(destination_id)] };
    }
    if (cuisine && cuisine !== "All") {
      filter["cuisine"] = { $regex: cuisine, $options: "i" };
    }

    const restaurants = await db.collection("restaurants").find(filter).sort({ rating: -1 }).toArray();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();

    const destMap = {};
    destinations.forEach((d) => {
      destMap[String(d._id)] = d.name;
    });

    restaurants.forEach((r) => {
      r.destination_name = destMap[String(r.destination_id)] || "India";
    });

    res.render("restaurants", {
      restaurants,
      destinations,
      selected_dest: destination_id || "",
      selected_cuisine: cuisine || "All"
    });
  } catch (err) {
    res.render("restaurants", { restaurants: [], destinations: [], selected_dest: "", selected_cuisine: "All" });
  }
});

// GET /attractions
router.get("/attractions", async (req, res) => {
  try {
    const db = getDb();
    const { destination_id, category } = req.query;

    let filter = {};
    if (destination_id) {
      filter["destination_id"] = { $in: [String(destination_id), toObjectId(destination_id)] };
    }
    if (category && category !== "All") {
      filter["category"] = { $regex: category, $options: "i" };
    }

    const attractions = await db.collection("attractions").find(filter).toArray();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();

    const destMap = {};
    destinations.forEach((d) => {
      destMap[String(d._id)] = d.name;
    });

    attractions.forEach((a) => {
      a.destination_name = destMap[String(a.destination_id)] || "India";
    });

    res.render("attractions", {
      attractions,
      destinations,
      selected_dest: destination_id || "",
      selected_category: category || "All"
    });
  } catch (err) {
    res.render("attractions", { attractions: [], destinations: [], selected_dest: "", selected_category: "All" });
  }
});

// GET /weather
router.get("/weather", async (req, res) => {
  try {
    const db = getDb();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();
    const selectedDestId = req.query.destination_id || (destinations[0] ? String(destinations[0]._id) : "");

    let targetDest = destinations.find((d) => String(d._id) === selectedDestId) || destinations[0];
    let weatherData = null;

    if (targetDest) {
      weatherData = await getWeather(targetDest.name, targetDest.latitude, targetDest.longitude);
    } else {
      weatherData = await getWeather("New Delhi", 28.6139, 77.209);
    }

    res.render("weather", {
      destinations,
      selected_dest_id: selectedDestId,
      current_dest: targetDest,
      weather: weatherData
    });
  } catch (err) {
    res.render("weather", { destinations: [], selected_dest_id: "", current_dest: null, weather: null });
  }
});

// GET /map
router.get("/map", async (req, res) => {
  try {
    const db = getDb();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();
    res.render("map", { destinations });
  } catch (err) {
    res.render("map", { destinations: [] });
  }
});

// GET /api/map-data
router.get("/api/map-data", async (req, res) => {
  try {
    const db = getDb();
    const markers = [];

    // 1. Destinations
    const destinations = await db.collection("destinations").find().toArray();
    destinations.forEach((d) => {
      if (d.latitude && d.longitude) {
        markers.push({
          type: "destination",
          id: String(d._id),
          name: d.name,
          location: d.location,
          lat: Number(d.latitude),
          lon: Number(d.longitude),
          rating: d.rating,
          budget: d.budget,
          image: d.image,
          url: `/destination/${d._id}`
        });
      }
    });

    // 2. Attractions
    const attractions = await db.collection("attractions").find().toArray();
    attractions.forEach((a) => {
      const parentDest = destinations.find((d) => String(d._id) === String(a.destination_id));
      if (parentDest && parentDest.latitude && parentDest.longitude) {
        const offsetLat = (Math.random() - 0.5) * 0.04;
        const offsetLon = (Math.random() - 0.5) * 0.04;
        markers.push({
          type: "attraction",
          id: String(a._id),
          name: a.name,
          location: parentDest.name,
          lat: Number(parentDest.latitude) + offsetLat,
          lon: Number(parentDest.longitude) + offsetLon,
          fee: a.entry_fee,
          category: a.category,
          image: a.image,
          url: `/destination/${parentDest._id}`
        });
      }
    });

    // 3. Hotels
    const hotels = await db.collection("hotels").find().toArray();
    hotels.forEach((h) => {
      const parentDest = destinations.find((d) => String(d._id) === String(h.destination_id));
      if (parentDest && parentDest.latitude && parentDest.longitude) {
        const offsetLat = (Math.random() - 0.5) * 0.03;
        const offsetLon = (Math.random() - 0.5) * 0.03;
        markers.push({
          type: "hotel",
          id: String(h._id),
          name: h.name,
          location: parentDest.name,
          lat: Number(parentDest.latitude) + offsetLat,
          lon: Number(parentDest.longitude) + offsetLon,
          price: h.price_per_night,
          rating: h.rating,
          image: h.image,
          url: `/hotels?destination_id=${parentDest._id}`
        });
      }
    });

    // 4. Restaurants
    const restaurants = await db.collection("restaurants").find().toArray();
    restaurants.forEach((r) => {
      const parentDest = destinations.find((d) => String(d._id) === String(r.destination_id));
      if (parentDest && parentDest.latitude && parentDest.longitude) {
        const offsetLat = (Math.random() - 0.5) * 0.035;
        const offsetLon = (Math.random() - 0.5) * 0.035;
        markers.push({
          type: "restaurant",
          id: String(r._id),
          name: r.name,
          location: parentDest.name,
          lat: Number(parentDest.latitude) + offsetLat,
          lon: Number(parentDest.longitude) + offsetLon,
          cuisine: r.cuisine,
          rating: r.rating,
          image: r.image,
          url: `/restaurants?destination_id=${parentDest._id}`
        });
      }
    });

    res.json({ count: markers.length, markers });
  } catch (err) {
    res.status(500).json({ count: 0, markers: [] });
  }
});

module.exports = router;
