/**
 * Main General Routes for TravelMate (JavaScript / Express)
 */

const express = require("express");
const router = express.Router();
const { getDb } = require("../config/db");

// GET /
router.get("/", async (req, res) => {
  try {
    const db = getDb();

    const popularDestinations = await db.collection("destinations").find().sort({ rating: -1 }).limit(6).toArray();

    const categories = [
      {
        name: "Adventure",
        icon: "bi-compass",
        count: await db.collection("destinations").countDocuments({ category: { $regex: "Adventure", $options: "i" } }),
        img: "https://images.unsplash.com/photo-1580618672591-eb180b1a973f?auto=format&fit=crop&w=400&q=80"
      },
      {
        name: "Nature",
        icon: "bi-tree",
        count: await db.collection("destinations").countDocuments({ category: { $regex: "Nature", $options: "i" } }),
        img: "https://images.unsplash.com/photo-1544644181-1484b3fdfc62?auto=format&fit=crop&w=400&q=80"
      },
      {
        name: "Historical",
        icon: "bi-bank",
        count: await db.collection("destinations").countDocuments({ category: { $regex: "Historical", $options: "i" } }),
        img: "https://images.unsplash.com/photo-1599661046289-e31897846e41?auto=format&fit=crop&w=400&q=80"
      },
      {
        name: "Beach",
        icon: "bi-water",
        count: await db.collection("destinations").countDocuments({ category: { $regex: "Beach", $options: "i" } }),
        img: "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=400&q=80"
      },
      {
        name: "Religious",
        icon: "bi-brightness-high",
        count: await db.collection("destinations").countDocuments({ category: { $regex: "Religious", $options: "i" } }),
        img: "https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=400&q=80"
      },
      {
        name: "Family",
        icon: "bi-people",
        count: await db.collection("destinations").countDocuments({ category: { $regex: "Family", $options: "i" } }),
        img: "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=400&q=80"
      },
      {
        name: "Food",
        icon: "bi-egg-fried",
        count: await db.collection("destinations").countDocuments({ category: { $regex: "Food", $options: "i" } }),
        img: "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=400&q=80"
      },
      {
        name: "Shopping",
        icon: "bi-bag",
        count: await db.collection("destinations").countDocuments({ category: { $regex: "Shopping", $options: "i" } }),
        img: "https://images.unsplash.com/photo-1555529669-e69e7aa0ba9a?auto=format&fit=crop&w=400&q=80"
      }
    ];

    const stats = {
      destinations: await db.collection("destinations").countDocuments({}),
      hotels: await db.collection("hotels").countDocuments({}),
      restaurants: await db.collection("restaurants").countDocuments({}),
      trips: (await db.collection("trips").countDocuments({})) + 142
    };

    res.render("index", {
      popular_destinations: popularDestinations,
      categories,
      stats
    });
  } catch (err) {
    console.error("Home route error:", err);
    res.render("index", { popular_destinations: [], categories: [], stats: {} });
  }
});

// GET /about
router.get("/about", (req, res) => {
  res.render("about");
});

// GET & POST /contact
router.get("/contact", (req, res) => {
  res.render("contact");
});

router.post("/contact", (req, res) => {
  const { name } = req.body;
  req.flash("success", `Thank you, ${name || "Traveler"}! Your message has been received. Our team will get back to you shortly.`);
  res.redirect("/contact");
});

// GET /guide
router.get("/guide", (req, res) => {
  res.render("guide");
});

// GET /safety
router.get("/safety", (req, res) => {
  res.render("safety");
});

// GET /green
router.get("/green", async (req, res) => {
  try {
    const db = getDb();
    const greenDestinations = await db.collection("destinations").find().sort({ eco_score: -1 }).limit(6).toArray();
    res.render("green", { green_destinations: greenDestinations, eco_destinations: greenDestinations });
  } catch (err) {
    res.render("green", { green_destinations: [], eco_destinations: [] });
  }
});

module.exports = router;
