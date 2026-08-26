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
      search: q || "",
      selected_category: category || "All",
      max_budget: budget_max || "",
      budget_max: budget_max || "",
      min_rating: rating_min || "",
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
      search: "",
      selected_category: "All",
      max_budget: "",
      budget_max: "",
      min_rating: "",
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
    const { destination_id, hotel_type, type, q, price } = req.query;

    let filter = {};
    if (destination_id) {
      filter["destination_id"] = { $in: [String(destination_id), toObjectId(destination_id)] };
    }
    const selectedType = type || hotel_type;
    if (selectedType && selectedType !== "All") {
      filter["$or"] = [
        { type: { $regex: selectedType, $options: "i" } },
        { hotel_type: { $regex: selectedType, $options: "i" } }
      ];
    }
    if (q && q.trim()) {
      const regex = { $regex: q.trim(), $options: "i" };
      filter["$or"] = [{ name: regex }, { location: regex }, { address: regex }];
    }
    if (price) {
      filter["$or"] = [
        { price: { $lte: Number(price) } },
        { price_per_night: { $lte: Number(price) } }
      ];
    }

    const hotels = await db.collection("hotels").find(filter).sort({ rating: -1 }).toArray();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();

    const destMap = {};
    destinations.forEach((d) => {
      destMap[String(d._id)] = d.name;
    });

    hotels.forEach((h) => {
      h.dest_name = destMap[String(h.destination_id)] || h.location || "India";
      h.destination_name = h.dest_name;
    });

    let wishlistHotelIds = [];
    if (req.session && req.session.userId) {
      const favs = await db.collection("favorites").find({
        $or: [{ user_id: req.session.userId }, { user_id: toObjectId(req.session.userId) }],
        item_type: "hotel"
      }).toArray();
      wishlistHotelIds = favs.map((f) => String(f.item_id));
    }

    const hotelTypes = ["All", "Luxury Resort", "Budget Hotel", "Homestay", "Hostel", "Heritage Palace", "Eco Resort", "Cottage", "Standard", "Luxury", "Budget", "Resort"];

    res.render("hotels", {
      hotels,
      destinations,
      search: q || "",
      selected_dest: destination_id || "",
      selected_type: selectedType || "All",
      max_price: price || "",
      hotel_types: hotelTypes,
      wishlist_hotel_ids: wishlistHotelIds,
      current_user_name: req.session && req.session.name ? req.session.name : ""
    });
  } catch (err) {
    console.error("Hotels error:", err);
    res.render("hotels", {
      hotels: [],
      destinations: [],
      search: "",
      selected_dest: "",
      selected_type: "All",
      max_price: "",
      hotel_types: [],
      wishlist_hotel_ids: [],
      current_user_name: ""
    });
  }
});

// GET /restaurants
router.get("/restaurants", async (req, res) => {
  try {
    const db = getDb();
    const { destination_id, cuisine, q, price } = req.query;

    let filter = {};
    if (destination_id) {
      filter["destination_id"] = { $in: [String(destination_id), toObjectId(destination_id)] };
    }
    if (cuisine && cuisine !== "All") {
      filter["cuisine"] = { $regex: cuisine, $options: "i" };
    }
    if (q && q.trim()) {
      const regex = { $regex: q.trim(), $options: "i" };
      filter["$or"] = [{ name: regex }, { location: regex }, { specialty: regex }, { popular_dishes: regex }];
    }
    if (price && price !== "All") {
      filter["price_range"] = price;
    }

    const restaurants = await db.collection("restaurants").find(filter).sort({ rating: -1 }).toArray();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();

    const destMap = {};
    destinations.forEach((d) => {
      destMap[String(d._id)] = d.name;
    });

    restaurants.forEach((r) => {
      r.dest_name = destMap[String(r.destination_id)] || r.location || "India";
      r.destination_name = r.dest_name;
    });

    let wishlistRestIds = [];
    if (req.session && req.session.userId) {
      const favs = await db.collection("favorites").find({
        $or: [{ user_id: req.session.userId }, { user_id: toObjectId(req.session.userId) }],
        item_type: "restaurant"
      }).toArray();
      wishlistRestIds = favs.map((f) => String(f.item_id));
    }

    const cuisines = ["All", "Indian", "North Indian", "South Indian", "Chinese", "Street Food", "Vegetarian", "Local Cuisine", "Cafe & Bakery", "Tibetan"];

    res.render("restaurants", {
      restaurants,
      destinations,
      search: q || "",
      selected_dest: destination_id || "",
      selected_cuisine: cuisine || "All",
      price_range: price || "All",
      cuisines,
      wishlist_rest_ids: wishlistRestIds
    });
  } catch (err) {
    console.error("Restaurants error:", err);
    res.render("restaurants", {
      restaurants: [],
      destinations: [],
      search: "",
      selected_dest: "",
      selected_cuisine: "All",
      price_range: "All",
      cuisines: [],
      wishlist_rest_ids: []
    });
  }
});

// GET /attractions
router.get("/attractions", async (req, res) => {
  try {
    const db = getDb();
    const { destination_id, category, q } = req.query;

    let filter = {};
    if (destination_id) {
      filter["destination_id"] = { $in: [String(destination_id), toObjectId(destination_id)] };
    }
    if (category && category !== "All") {
      filter["category"] = { $regex: category, $options: "i" };
    }
    if (q && q.trim()) {
      const regex = { $regex: q.trim(), $options: "i" };
      filter["$or"] = [{ name: regex }, { description: regex }, { category: regex }];
    }

    const attractions = await db.collection("attractions").find(filter).toArray();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();

    const destMap = {};
    destinations.forEach((d) => {
      destMap[String(d._id)] = d.name;
    });

    attractions.forEach((a) => {
      a.dest_name = destMap[String(a.destination_id)] || "India";
      a.destination_name = a.dest_name;
    });

    const categories = ["All", "Adventure", "Historical", "Nature", "Religious", "Beach", "Wildlife", "Sightseeing"];

    res.render("attractions", {
      attractions,
      destinations,
      search: q || "",
      selected_dest: destination_id || "",
      selected_category: category || "All",
      categories
    });
  } catch (err) {
    console.error("Attractions error:", err);
    res.render("attractions", {
      attractions: [],
      destinations: [],
      search: "",
      selected_dest: "",
      selected_category: "All",
      categories: []
    });
  }
});

// GET /weather
router.get("/weather", async (req, res) => {
  try {
    const db = getDb();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();
    const cityQuery = req.query.city;
    const selectedDestId = req.query.destination_id || "";

    let targetDest = null;
    if (selectedDestId) {
      targetDest = destinations.find((d) => String(d._id) === selectedDestId);
    } else if (cityQuery && cityQuery.trim()) {
      targetDest = destinations.find((d) => d.name.toLowerCase().includes(cityQuery.toLowerCase().trim()));
    }

    if (!targetDest && destinations.length > 0) {
      targetDest = destinations[0];
    }

    const cityName = cityQuery ? cityQuery.trim() : (targetDest ? targetDest.name : "New Delhi");
    const lat = targetDest ? targetDest.latitude : 28.6139;
    const lon = targetDest ? targetDest.longitude : 77.209;

    const weatherData = await getWeather(cityName, lat, lon);

    res.render("weather", {
      destinations,
      city: cityName,
      selected_dest_id: targetDest ? String(targetDest._id) : selectedDestId,
      current_dest: targetDest,
      weather: weatherData
    });
  } catch (err) {
    console.error("Weather error:", err);
    res.render("weather", {
      destinations: [],
      city: "New Delhi",
      selected_dest_id: "",
      current_dest: null,
      weather: null
    });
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
          price: h.price_per_night || h.price || 2000,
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
