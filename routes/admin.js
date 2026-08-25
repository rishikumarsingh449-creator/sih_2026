/**
 * Admin Panel & CRUD Management Routes (JavaScript / Express)
 */

const express = require("express");
const router = express.Router();
const { getDb, toObjectId } = require("../config/db");
const { isAdmin } = require("./auth");

// GET /admin
router.get("/admin", isAdmin, async (req, res) => {
  try {
    const db = getDb();

    const stats = {
      total_users: await db.collection("users").countDocuments({}),
      total_destinations: await db.collection("destinations").countDocuments({}),
      total_trips: await db.collection("trips").countDocuments({}),
      total_hotels: await db.collection("hotels").countDocuments({}),
      total_restaurants: await db.collection("restaurants").countDocuments({}),
      total_attractions: await db.collection("attractions").countDocuments({}),
      total_reviews: await db.collection("reviews").countDocuments({})
    };

    const recentUsers = await db.collection("users").find().sort({ _id: -1 }).limit(5).toArray();
    const recentTrips = await db.collection("trips").find().sort({ _id: -1 }).limit(5).toArray();
    const recentReviews = await db.collection("reviews").find().sort({ _id: -1 }).limit(5).toArray();

    res.render("admin/dashboard", {
      stats,
      recent_users: recentUsers,
      recent_trips: recentTrips,
      recent_reviews: recentReviews
    });
  } catch (err) {
    console.error("Admin dashboard error:", err);
    res.redirect("/");
  }
});

// ---------------------- DESTINATIONS CRUD ----------------------
router.get("/admin/destinations", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();
    res.render("admin/destinations", { destinations });
  } catch (err) {
    res.redirect("/admin");
  }
});

router.post("/admin/destinations/add", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    const { name, location, state, description, category, budget, best_time, rating, eco_score, latitude, longitude, image, things_to_do, local_food, recommended_duration } = req.body;

    const categories = (category || "").split(",").map((c) => c.trim()).filter(Boolean);
    const thingsList = (things_to_do || "").split(",").map((t) => t.trim()).filter(Boolean);
    const foodList = (local_food || "").split(",").map((f) => f.trim()).filter(Boolean);

    const newDest = {
      name: (name || "").trim(),
      location: (location || "").trim(),
      state: (state || "").trim(),
      description: (description || "").trim(),
      category: categories.length ? categories : ["Nature"],
      budget: Number(budget) || 8000,
      best_time: best_time || "October to March",
      recommended_duration: recommended_duration || "3 to 4 Days",
      rating: Number(rating) || 4.5,
      eco_score: Number(eco_score) || 80,
      latitude: Number(latitude) || 20.5937,
      longitude: Number(longitude) || 78.9629,
      image: (image || "").trim() || "https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=1200&q=80",
      things_to_do: thingsList,
      local_food: foodList
    };

    await db.collection("destinations").insertOne(newDest);
    req.flash("success", `Destination '${newDest.name}' added successfully!`);
    res.redirect("/admin/destinations");
  } catch (err) {
    req.flash("danger", "Could not add destination.");
    res.redirect("/admin/destinations");
  }
});

router.post("/admin/destinations/edit/:id", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    const { name, location, state, description, category, budget, best_time, rating, eco_score, latitude, longitude, image, things_to_do, local_food, recommended_duration } = req.body;

    const categories = (category || "").split(",").map((c) => c.trim()).filter(Boolean);
    const thingsList = (things_to_do || "").split(",").map((t) => t.trim()).filter(Boolean);
    const foodList = (local_food || "").split(",").map((f) => f.trim()).filter(Boolean);

    const updateFields = {
      name: (name || "").trim(),
      location: (location || "").trim(),
      state: (state || "").trim(),
      description: (description || "").trim(),
      category: categories.length ? categories : ["Nature"],
      budget: Number(budget) || 8000,
      best_time: best_time || "October to March",
      recommended_duration: recommended_duration || "3 to 4 Days",
      rating: Number(rating) || 4.5,
      eco_score: Number(eco_score) || 80,
      latitude: Number(latitude) || 20.5937,
      longitude: Number(longitude) || 78.9629,
      image: (image || "").trim() || "https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=1200&q=80",
      things_to_do: thingsList,
      local_food: foodList
    };

    await db.collection("destinations").updateOne({ _id: toObjectId(req.params.id) }, { $set: updateFields });
    req.flash("success", `Destination '${updateFields.name}' updated successfully!`);
    res.redirect("/admin/destinations");
  } catch (err) {
    req.flash("danger", "Could not update destination.");
    res.redirect("/admin/destinations");
  }
});

router.post("/admin/destinations/delete/:id", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    await db.collection("destinations").deleteOne({ _id: toObjectId(req.params.id) });
    req.flash("info", "Destination deleted successfully.");
    res.redirect("/admin/destinations");
  } catch (err) {
    res.redirect("/admin/destinations");
  }
});

// ---------------------- HOTELS CRUD ----------------------
router.get("/admin/hotels", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    const hotels = await db.collection("hotels").find().sort({ name: 1 }).toArray();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();

    const destMap = {};
    destinations.forEach((d) => {
      destMap[String(d._id)] = d.name;
    });

    hotels.forEach((h) => {
      h.destination_name = destMap[String(h.destination_id)] || "Unknown";
    });

    res.render("admin/hotels", { hotels, destinations });
  } catch (err) {
    res.redirect("/admin");
  }
});

router.post("/admin/hotels/add", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    const { destination_id, name, type, price_per_night, rating, address, amenities, image } = req.body;
    const amenitiesList = (amenities || "").split(",").map((a) => a.trim()).filter(Boolean);

    const newHotel = {
      destination_id: String(destination_id),
      name: (name || "").trim(),
      type: type || "Hotel",
      price_per_night: Number(price_per_night) || 2000,
      rating: Number(rating) || 4.2,
      address: (address || "").trim(),
      amenities: amenitiesList,
      image: (image || "").trim() || "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80"
    };

    await db.collection("hotels").insertOne(newHotel);
    req.flash("success", `Hotel '${newHotel.name}' added successfully!`);
    res.redirect("/admin/hotels");
  } catch (err) {
    res.redirect("/admin/hotels");
  }
});

router.post("/admin/hotels/delete/:id", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    await db.collection("hotels").deleteOne({ _id: toObjectId(req.params.id) });
    req.flash("info", "Hotel deleted successfully.");
    res.redirect("/admin/hotels");
  } catch (err) {
    res.redirect("/admin/hotels");
  }
});

// ---------------------- RESTAURANTS CRUD ----------------------
router.get("/admin/restaurants", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    const restaurants = await db.collection("restaurants").find().sort({ name: 1 }).toArray();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();

    const destMap = {};
    destinations.forEach((d) => {
      destMap[String(d._id)] = d.name;
    });

    restaurants.forEach((r) => {
      r.destination_name = destMap[String(r.destination_id)] || "Unknown";
    });

    res.render("admin/restaurants", { restaurants, destinations });
  } catch (err) {
    res.redirect("/admin");
  }
});

router.post("/admin/restaurants/add", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    const { destination_id, name, cuisine, price_range, rating, specialty, address, image } = req.body;

    const newRest = {
      destination_id: String(destination_id),
      name: (name || "").trim(),
      cuisine: cuisine || "North Indian",
      price_range: price_range || "Moderate",
      rating: Number(rating) || 4.3,
      specialty: (specialty || "").trim(),
      address: (address || "").trim(),
      image: (image || "").trim() || "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=600&q=80"
    };

    await db.collection("restaurants").insertOne(newRest);
    req.flash("success", `Restaurant '${newRest.name}' added successfully!`);
    res.redirect("/admin/restaurants");
  } catch (err) {
    res.redirect("/admin/restaurants");
  }
});

router.post("/admin/restaurants/delete/:id", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    await db.collection("restaurants").deleteOne({ _id: toObjectId(req.params.id) });
    req.flash("info", "Restaurant deleted successfully.");
    res.redirect("/admin/restaurants");
  } catch (err) {
    res.redirect("/admin/restaurants");
  }
});

// ---------------------- ATTRACTIONS CRUD ----------------------
router.get("/admin/attractions", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    const attractions = await db.collection("attractions").find().sort({ name: 1 }).toArray();
    const destinations = await db.collection("destinations").find().sort({ name: 1 }).toArray();

    const destMap = {};
    destinations.forEach((d) => {
      destMap[String(d._id)] = d.name;
    });

    attractions.forEach((a) => {
      a.destination_name = destMap[String(a.destination_id)] || "Unknown";
    });

    res.render("admin/attractions", { attractions, destinations });
  } catch (err) {
    res.redirect("/admin");
  }
});

router.post("/admin/attractions/add", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    const { destination_id, name, category, entry_fee, recommended_time, description, image } = req.body;

    const newAtt = {
      destination_id: String(destination_id),
      name: (name || "").trim(),
      category: category || "Sightseeing",
      entry_fee: Number(entry_fee) || 0,
      recommended_time: recommended_time || "2 Hours",
      description: (description || "").trim(),
      image: (image || "").trim() || "https://images.unsplash.com/photo-1544644181-1484b3fdfc62?auto=format&fit=crop&w=600&q=80"
    };

    await db.collection("attractions").insertOne(newAtt);
    req.flash("success", `Attraction '${newAtt.name}' added successfully!`);
    res.redirect("/admin/attractions");
  } catch (err) {
    res.redirect("/admin/attractions");
  }
});

router.post("/admin/attractions/delete/:id", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    await db.collection("attractions").deleteOne({ _id: toObjectId(req.params.id) });
    req.flash("info", "Attraction deleted successfully.");
    res.redirect("/admin/attractions");
  } catch (err) {
    res.redirect("/admin/attractions");
  }
});

// ---------------------- USERS MANAGEMENT ----------------------
router.get("/admin/users", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    const users = await db.collection("users").find().sort({ created_at: -1 }).toArray();
    res.render("admin/users", { users });
  } catch (err) {
    res.redirect("/admin");
  }
});

router.post("/admin/users/toggle/:id", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    const user = await db.collection("users").findOne({ _id: toObjectId(req.params.id) });
    if (user) {
      if (user.role === "admin") {
        req.flash("warning", "Cannot deactivate administrator account.");
      } else {
        const newStatus = user.is_active === false ? true : false;
        await db.collection("users").updateOne({ _id: toObjectId(req.params.id) }, { $set: { is_active: newStatus } });
        req.flash("info", `User '${user.name}' status updated.`);
      }
    }
    res.redirect("/admin/users");
  } catch (err) {
    res.redirect("/admin/users");
  }
});

// ---------------------- REVIEWS MODERATION ----------------------
router.get("/admin/reviews", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    const reviews = await db.collection("reviews").find().sort({ _id: -1 }).toArray();
    const destinations = await db.collection("destinations").find().toArray();

    const destMap = {};
    destinations.forEach((d) => {
      destMap[String(d._id)] = d.name;
    });

    reviews.forEach((r) => {
      r.destination_name = destMap[String(r.destination_id)] || "Unknown Destination";
    });

    res.render("admin/reviews", { reviews });
  } catch (err) {
    res.redirect("/admin");
  }
});

router.post("/admin/reviews/delete/:id", isAdmin, async (req, res) => {
  try {
    const db = getDb();
    await db.collection("reviews").deleteOne({ _id: toObjectId(req.params.id) });
    req.flash("info", "Review removed by administrator.");
    res.redirect("/admin/reviews");
  } catch (err) {
    res.redirect("/admin/reviews");
  }
});

module.exports = router;
