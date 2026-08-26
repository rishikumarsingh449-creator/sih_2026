/**
 * AI Routes & API Endpoints for TravelMate (JavaScript / Express)
 * Provides AI Travel Copilot chat, Generative Itineraries, Smart Packing lists, and Destination Insights.
 */

const express = require("express");
const router = express.Router();
const { getDb } = require("../config/db");
const {
  generateTravelChatResponse,
  generateAIItinerary,
  generateAIPackingList,
  generateAIDestinationInsights
} = require("../services/ai");

// GET /ai-assistant - Dedicated AI Travel Advisor & Copilot View
router.get("/ai-assistant", async (req, res) => {
  try {
    const db = getDb();
    const destinations = await db.collection("destinations").find().project({ name: 1, location: 1, image: 1 }).toArray();
    res.render("ai_assistant", { destinations });
  } catch (err) {
    res.render("ai_assistant", { destinations: [] });
  }
});

// GET /ai-packing - Dedicated AI Smart Packing Checklist Generator
router.get("/ai-packing", async (req, res) => {
  try {
    const db = getDb();
    const destinations = await db.collection("destinations").find().project({ name: 1, location: 1 }).toArray();
    const destParam = req.query.destination || "Manali";
    const durationParam = Number(req.query.duration) || 4;
    const seasonParam = req.query.season || "Pleasant / Spring";
    const styleParam = req.query.travelStyle || "Adventure & Sightseeing";

    const initialList = await generateAIPackingList({
      destination: destParam,
      duration: durationParam,
      season: seasonParam,
      travelStyle: styleParam
    });

    res.render("ai_packing", {
      destinations,
      packingList: initialList,
      params: {
        destination: destParam,
        duration: durationParam,
        season: seasonParam,
        travelStyle: styleParam
      }
    });
  } catch (err) {
    console.error("AI Packing page error:", err);
    res.render("ai_packing", { destinations: [], packingList: null, params: {} });
  }
});

// POST /api/ai/chat - Real-time conversational AI copilot
router.post("/api/ai/chat", async (req, res) => {
  try {
    const { message, history, context, destination } = req.body;
    if (!message || !message.trim()) {
      return res.status(400).json({ success: false, error: "Message is required" });
    }

    const response = await generateTravelChatResponse({
      message: message.trim(),
      history: history || [],
      context: context || {},
      destination: destination || ""
    });

    res.json({
      success: true,
      reply: response.reply,
      provider: response.provider,
      model: response.model
    });
  } catch (err) {
    console.error("AI Chat API error:", err);
    res.status(500).json({
      success: false,
      error: "Could not generate AI response",
      reply: "Sorry, I encountered a temporary hiccup. Please ask your travel question again!"
    });
  }
});

// POST /api/ai/itinerary - JSON endpoint for Generative AI Itinerary
router.post("/api/ai/itinerary", async (req, res) => {
  try {
    const {
      destination = "Manali",
      duration = 3,
      travelers = 2,
      budget = 15000,
      travelStyle = "Balanced",
      pace = "Moderate",
      dietary = "All",
      interests = [],
      prompt = ""
    } = req.body;

    const plan = await generateAIItinerary({
      destination,
      duration,
      travelers,
      budget,
      travelStyle,
      pace,
      dietary,
      interests: Array.isArray(interests) ? interests : [interests],
      prompt
    });

    res.json({ success: true, plan });
  } catch (err) {
    console.error("AI Itinerary API error:", err);
    res.status(500).json({ success: false, error: "Could not generate AI itinerary" });
  }
});

// POST /api/ai/packing-list - JSON endpoint for AI Packing Checklist
router.post("/api/ai/packing-list", async (req, res) => {
  try {
    const {
      destination = "Manali",
      duration = 3,
      season = "Pleasant",
      travelers = "Solo",
      travelStyle = "Adventure",
      activities = []
    } = req.body;

    const checklist = await generateAIPackingList({
      destination,
      duration,
      season,
      travelers,
      travelStyle,
      activities: Array.isArray(activities) ? activities : [activities]
    });

    res.json({ success: true, checklist });
  } catch (err) {
    console.error("AI Packing List API error:", err);
    res.status(500).json({ success: false, error: "Could not generate packing checklist" });
  }
});

// POST /api/ai/destination-insights - Instant AI Destination Synthesis
router.post("/api/ai/destination-insights", async (req, res) => {
  try {
    const { destinationName, category, location, description } = req.body;
    const insights = await generateAIDestinationInsights({
      destinationName: destinationName || "Manali",
      category: category || "Adventure",
      location: location || "India",
      description: description || ""
    });

    res.json({ success: true, insights });
  } catch (err) {
    console.error("AI Destination Insights API error:", err);
    res.status(500).json({ success: false, error: "Could not generate destination insights" });
  }
});

module.exports = router;
