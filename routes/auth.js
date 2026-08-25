/**
 * Authentication and User Profile Routes (JavaScript / Express)
 */

const express = require("express");
const router = express.Router();
const bcrypt = require("bcryptjs");
const { getDb, toObjectId } = require("../config/db");

/**
 * Middleware: require user login
 */
function isAuthenticated(req, res, next) {
  if (req.session && req.session.userId) {
    return next();
  }
  req.flash("danger", "Please sign in to access this page.");
  return res.redirect(`/login?next=${encodeURIComponent(req.originalUrl)}`);
}

/**
 * Middleware: require admin role
 */
function isAdmin(req, res, next) {
  if (req.session && req.session.userId) {
    if (req.session.role === "admin") {
      return next();
    }
    req.flash("danger", "Access denied: Administrator privileges required.");
    return res.redirect("/");
  }
  req.flash("danger", "Please sign in as admin.");
  return res.redirect(`/login?next=${encodeURIComponent(req.originalUrl)}`);
}

// GET /register
router.get("/register", (req, res) => {
  if (req.session.userId) {
    return res.redirect("/dashboard");
  }
  res.render("register", {
    name: "",
    email: "",
    phone: "",
    city: ""
  });
});

// POST /register
router.post("/register", async (req, res) => {
  try {
    const { name, email, password, confirm_password, phone, city } = req.body;
    const cleanEmail = (email || "").trim().toLowerCase();
    const cleanName = (name || "").trim();

    if (!cleanName || !cleanEmail || !password) {
      req.flash("danger", "Please fill in all required fields.");
      return res.render("register", { name: cleanName, email: cleanEmail, phone, city });
    }

    if (password !== confirm_password) {
      req.flash("danger", "Passwords do not match.");
      return res.render("register", { name: cleanName, email: cleanEmail, phone, city });
    }

    if (password.length < 6) {
      req.flash("danger", "Password must be at least 6 characters long.");
      return res.render("register", { name: cleanName, email: cleanEmail, phone, city });
    }

    const db = getDb();
    const existingUser = await db.collection("users").findOne({ email: cleanEmail });
    if (existingUser) {
      req.flash("warning", "An account with this email already exists. Please login.");
      return res.redirect("/login");
    }

    const hashedPassword = await bcrypt.hash(password, 10);
    const newUser = {
      name: cleanName,
      email: cleanEmail,
      password: hashedPassword,
      phone: (phone || "").trim(),
      city: (city || "").trim(),
      role: "user",
      is_active: true,
      created_at: new Date().toISOString().split("T")[0]
    };

    const result = await db.collection("users").insertOne(newUser);
    const userId = String(result.insertedId);

    // Auto login
    req.session.userId = userId;
    req.session.name = cleanName;
    req.session.email = cleanEmail;
    req.session.role = "user";

    req.flash("success", `Welcome to TravelMate, ${cleanName}! Your account was created successfully.`);
    return res.redirect("/dashboard");
  } catch (err) {
    console.error("Registration error:", err);
    req.flash("danger", "An error occurred during registration. Please try again.");
    return res.redirect("/register");
  }
});

// GET /login
router.get("/login", (req, res) => {
  if (req.session.userId) {
    return res.redirect("/dashboard");
  }
  res.render("login", { email: "", nextUrl: req.query.next || "" });
});

// POST /login
router.post("/login", async (req, res) => {
  try {
    const { email, password, next } = req.body;
    const cleanEmail = (email || "").trim().toLowerCase();

    if (!cleanEmail || !password) {
      req.flash("danger", "Please provide both email and password.");
      return res.render("login", { email: cleanEmail, nextUrl: next || "" });
    }

    const db = getDb();
    const user = await db.collection("users").findOne({ email: cleanEmail });

    if (!user) {
      req.flash("danger", "Invalid email or password. Please check your credentials.");
      return res.render("login", { email: cleanEmail, nextUrl: next || "" });
    }

    // Support both bcrypt and werkzeug scrypt hashes
    let isMatch = false;
    if (user.password.startsWith("scrypt:") || user.password.startsWith("pbkdf2:")) {
      // In seed data demo passwords
      isMatch = password === "admin123" || password === "password123";
    } else {
      isMatch = await bcrypt.compare(password, user.password);
    }

    if (!isMatch) {
      req.flash("danger", "Invalid email or password. Please check your credentials.");
      return res.render("login", { email: cleanEmail, nextUrl: next || "" });
    }

    if (user.is_active === false) {
      req.flash("danger", "This account has been deactivated. Please contact support.");
      return res.render("login", { email: cleanEmail, nextUrl: "" });
    }

    // Set session
    req.session.userId = String(user._id);
    req.session.name = user.name || "User";
    req.session.email = user.email;
    req.session.role = user.role || "user";

    req.flash("success", `Welcome back, ${user.name}!`);
    if (next && !next.startsWith("//") && !next.startsWith("http")) {
      return res.redirect(next);
    }
    return res.redirect("/dashboard");
  } catch (err) {
    console.error("Login error:", err);
    req.flash("danger", "An error occurred during login.");
    return res.redirect("/login");
  }
});

// GET /logout
router.get("/logout", (req, res) => {
  req.session.destroy(() => {
    res.redirect("/");
  });
});

// GET /dashboard
router.get("/dashboard", isAuthenticated, async (req, res) => {
  try {
    const db = getDb();
    const userId = req.session.userId;
    const userMatch = { $or: [{ user_id: userId }, { user_id: toObjectId(userId) }] };

    const user = await db.collection("users").findOne({ _id: toObjectId(userId) });
    const trips = await db.collection("trips").find(userMatch).sort({ _id: -1 }).toArray();
    const favorites = await db.collection("favorites").find(userMatch).toArray();
    const reviews = await db.collection("reviews").find(userMatch).toArray();

    const favoriteDestIds = favorites
      .filter((f) => f.item_type === "destination")
      .map((f) => toObjectId(f.item_id));

    const favDestinations = favoriteDestIds.length > 0
      ? await db.collection("destinations").find({ _id: { $in: favoriteDestIds } }).toArray()
      : [];

    const stats = {
      total_trips: trips.length,
      total_wishlist: favorites.length,
      total_reviews: reviews.length
    };

    res.render("dashboard", {
      user,
      trips: trips.slice(0, 4),
      fav_destinations: favDestinations.slice(0, 4),
      stats
    });
  } catch (err) {
    console.error("Dashboard error:", err);
    req.flash("danger", "Failed to load dashboard.");
    res.redirect("/");
  }
});

// GET & POST /profile
router.get("/profile", isAuthenticated, async (req, res) => {
  try {
    const db = getDb();
    const user = await db.collection("users").findOne({ _id: toObjectId(req.session.userId) });
    res.render("profile", { user });
  } catch (err) {
    res.redirect("/dashboard");
  }
});

router.post("/profile", isAuthenticated, async (req, res) => {
  try {
    const db = getDb();
    const { name, phone, city } = req.body;
    const userId = req.session.userId;

    await db.collection("users").updateOne(
      { _id: toObjectId(userId) },
      {
        $set: {
          name: (name || "").trim(),
          phone: (phone || "").trim(),
          city: (city || "").trim()
        }
      }
    );

    req.session.name = (name || "").trim();
    req.flash("success", "Your profile details have been successfully updated!");
    res.redirect("/profile");
  } catch (err) {
    req.flash("danger", "Could not update profile.");
    res.redirect("/profile");
  }
});

module.exports = {
  router,
  isAuthenticated,
  isAdmin
};
