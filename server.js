/**
 * TravelMate – Smart Travel & Tourism Planner
 * Main Express Application Entrypoint (JavaScript / Node.js)
 */

const path = require("path");
require("dotenv").config({ path: path.resolve(__dirname, ".env") });

const express = require("express");
const session = require("express-session");
const { MongoStore } = require("connect-mongo");
const flash = require("connect-flash");
const expressLayouts = require("express-ejs-layouts");

const { initDb, getDb, toObjectId } = require("./config/db");
const { seedDatabase } = require("./database/seed_data");

// Import Route Handlers
const authRoutes = require("./routes/auth").router;
const mainRoutes = require("./routes/main");
const destinationRoutes = require("./routes/destinations");
const tripRoutes = require("./routes/trips");
const reviewRoutes = require("./routes/reviews");
const adminRoutes = require("./routes/admin");
const aiRoutes = require("./routes/ai");

const app = express();
const PORT = process.env.PORT || 5000;

// Trust proxy for Vercel / Cloud deployments
app.set("trust proxy", 1);

// View Engine Setup (EJS + Layouts)
app.set("view engine", "ejs");
app.set("views", path.resolve(process.cwd(), "views"));
app.use(expressLayouts);
app.set("layout", "layout");

// Body Parsing & Static Assets
app.use(express.urlencoded({ extended: true }));
app.use(express.json());
app.use(express.static(path.join(process.cwd(), "static")));
app.use(express.static(path.join(process.cwd(), "public")));

// Session & Flash Messages with MongoDB Atlas Persistence (Essential for Serverless / Vercel)
let sessionStore;
if (process.env.MONGO_URI) {
  try {
    sessionStore = MongoStore.create({
      mongoUrl: process.env.MONGO_URI,
      dbName: "travelmate_db",
      collectionName: "sessions",
      ttl: 14 * 24 * 60 * 60, // 14 days
      autoRemove: "native"
    });
  } catch (err) {
    console.warn("MongoStore initialization warning, using memory fallback:", err.message);
  }
}

app.use(
  session({
    secret: process.env.SESSION_SECRET || process.env.SECRET_KEY || "travelmate_secret_2026",
    resave: false,
    saveUninitialized: false,
    store: sessionStore,
    cookie: {
      maxAge: 1000 * 60 * 60 * 24 * 14, // 14 days
      httpOnly: true,
      sameSite: "lax"
    }
  })
);
app.use(flash());

// Ensure Database is initialized before handling requests (Serverless / Vercel compatibility)
app.use(async (req, res, next) => {
  try {
    await initDb();
  } catch (err) {
    console.error("[DB MIDDLEWARE ERROR]", err.message);
  }
  next();
});

// Global View Variables & Locals Middleware
app.use(async (req, res, next) => {
  res.locals.session = req.session || {};
  res.locals.flash = {
    success: req.flash("success"),
    danger: req.flash("danger"),
    warning: req.flash("warning"),
    info: req.flash("info")
  };
  res.locals.currentPath = req.path;
  res.locals.wishlist_count = 0;

  if (req.session && req.session.userId) {
    try {
      const db = getDb();
      const count = await db.collection("favorites").countDocuments({
        $or: [{ user_id: req.session.userId }, { user_id: toObjectId(req.session.userId) }]
      });
      res.locals.wishlist_count = count;
    } catch (e) {
      res.locals.wishlist_count = 0;
    }
  }

  next();
});

// Register Routes
app.use("/", mainRoutes);
app.use("/", authRoutes);
app.use("/", destinationRoutes);
app.use("/", tripRoutes);
app.use("/", reviewRoutes);
app.use("/", adminRoutes);
app.use("/", aiRoutes);

// 404 Error Handler
app.use((req, res) => {
  res.status(404).render("404", { message: "The requested travel page or resource was not found." });
});

// Server Initialization
async function startServer() {
  try {
    console.log("[STARTING] Initializing TravelMate Database connection...");
    await initDb();
    
    // Auto-seed if collections are empty
    try {
      await seedDatabase(false);
    } catch (seedErr) {
      console.log(`Seed note: ${seedErr.message}`);
    }

    app.listen(PORT, () => {
      console.log(`=======================================================`);
      console.log(`  🚀 TravelMate Web Server running in JavaScript!`);
      console.log(`  🌐 Local URL: http://127.0.0.1:${PORT}`);
      console.log(`  📁 Database: MongoDB Atlas (travelmate_db)`);
      console.log(`=======================================================\n`);
    });
  } catch (err) {
    console.error(`[FATAL ERROR] Could not start TravelMate server:`, err);
    process.exit(1);
  }
}

if (require.main === module) {
  startServer();
}

module.exports = { app, startServer };
