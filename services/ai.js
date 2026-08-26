/**
 * TravelMate – AI Intelligence & Generative Travel Service
 * Supports Google Gemini API (gemini-1.5-flash / gemini-2.0-flash / gemini-pro)
 * with a comprehensive built-in Intelligent Fallback NLP & Travel Knowledge Engine.
 */

const { getDb, toObjectId } = require("../config/db");

const GEMINI_API_KEY = process.env.GEMINI_API_KEY || process.env.GOOGLE_API_KEY || "";
const GEMINI_MODEL = process.env.GEMINI_MODEL || "gemini-1.5-flash";

/**
 * Helper to call Google Gemini REST API if API key is provided
 */
async function callGeminiAPI(prompt, systemInstruction = "") {
  if (!GEMINI_API_KEY || GEMINI_API_KEY.includes("your_") || GEMINI_API_KEY.length < 10) {
    return null;
  }

  try {
    const url = `https://generativelanguage.googleapis.com/v1beta/models/${GEMINI_MODEL}:generateContent?key=${GEMINI_API_KEY}`;
    const payload = {
      contents: [
        {
          role: "user",
          parts: [{ text: (systemInstruction ? `[System: ${systemInstruction}]\n\n` : "") + prompt }]
        }
      ],
      generationConfig: {
        temperature: 0.7,
        topK: 40,
        topP: 0.95,
        maxOutputTokens: 2048
      }
    };

    const response = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    if (!response.ok) {
      console.warn(`Gemini API returned status ${response.status}: ${await response.text()}`);
      return null;
    }

    const data = await response.json();
    const candidateText = data.candidates?.[0]?.content?.parts?.[0]?.text;
    return candidateText || null;
  } catch (err) {
    console.warn(`Gemini API connection error: ${err.message}. Falling back to Smart AI Engine.`);
    return null;
  }
}

/**
 * Built-in Intelligent Fallback & Knowledge Synthesis Engine
 */
const DESTINATION_KNOWLEDGE_BASE = {
  manali: {
    state: "Himachal Pradesh",
    bestSeason: "October to June (Snow in Dec-Feb)",
    vibe: "Snow mountains, adventure, pine forests, cafe culture",
    topSpots: ["Solang Valley", "Rohtang Pass", "Old Manali Cafes", "Hadimba Temple", "Jogini Waterfall", "Atal Tunnel"],
    foods: ["Siddu with Ghee", "Trout Fish", "Thukpa & Momos", "Kullu Dham", "Apple Cider"],
    budgetDaily: 2500,
    packingMusts: ["Heavy thermal fleece", "Waterproof boots", "UV sunglasses", "Lip balm & moisturizer", "Woolen gloves & beanie"]
  },
  goa: {
    state: "Goa",
    bestSeason: "November to March",
    vibe: "Sun, golden beaches, water sports, nightlife, Portuguese architecture",
    topSpots: ["Palolem Beach", "Fort Aguada", "Fontainhas Latin Quarter", "Dudhsagar Falls", "Anjuna Flea Market", "Chapora Fort"],
    foods: ["Goan Fish Curry Thali", "Pork Vindaloo", "Bebinca", "Prawn Balchão", "Feni & Kokum Soda"],
    budgetDaily: 2800,
    packingMusts: ["Breathable cottons", "High SPF 50+ sunscreen", "Swimwear & beach cover-ups", "Dry bag for boat trips", "Flip-flops & shades"]
  },
  jaipur: {
    state: "Rajasthan",
    bestSeason: "October to March",
    vibe: "Royal palaces, majestic forts, vibrant bazaars, colorful culture",
    topSpots: ["Amber Fort", "Hawa Mahal", "City Palace", "Nahargarh Fort Sunset Point", "Jantar Mantar", "Bapu Bazaar"],
    foods: ["Dal Baati Churma", "Pyaaz Kachori at Rawat", "Laal Maas", "Ghevar", "Lassi at Lassiwala"],
    budgetDaily: 2200,
    packingMusts: ["Comfortable walking shoes", "Cotton ethnic wear", "Sun hat & shades", "Shawl for evening chill", "Power bank for photography"]
  },
  kerala: {
    state: "Kerala",
    bestSeason: "September to March",
    vibe: "Serene backwaters, emerald tea gardens, spice plantations, Ayurveda",
    topSpots: ["Alleppey Houseboats", "Munnar Tea Gardens", "Varkala Cliff Beach", "Fort Kochi Artsy Lanes", "Periyar Wildlife Sanctuary"],
    foods: ["Kerala Sadya on Banana Leaf", "Appam with Ishtu", "Karimeen Pollichathu", "Malabar Parotta & Beef/Chicken Roast", "Tender Coconut Pudding"],
    budgetDaily: 2600,
    packingMusts: ["Light linen clothing", "Mosquito repellent", "Umbrella/rain poncho", "Comfortable sandals", "Herbal skincare"]
  },
  varanasi: {
    state: "Uttar Pradesh",
    bestSeason: "October to March",
    vibe: "Spiritual awakening, ancient ghats, Ganga Aarti, deep heritage",
    topSpots: ["Dashashwamedh Ghat Aarti", "Assi Ghat Sunrise", "Kashi Vishwanath Temple", "Sarnath Buddhist Site", "Boat ride at dawn"],
    foods: ["Banarasi Paan", "Kachori Jalebi", "Blue Lassi", "Malaiyo (Winter sweet)", "Tamatar Chaat"],
    budgetDaily: 1800,
    packingMusts: ["Modest respectful clothing", "Easy slip-on slip-off footwear", "Hand sanitizer & wet wipes", "Camera with low-light lens", "Cotton scarf/dupatta"]
  },
  leh: {
    state: "Ladakh",
    bestSeason: "May to September",
    vibe: "High-altitude desert, surreal lakes, ancient gompas, stargazing",
    topSpots: ["Pangong Tso", "Nubra Valley via Khardung La", "Magnetic Hill", "Thiksey Monastery", "Shanti Stupa"],
    foods: ["Tibetan Butter Tea", "Skyu (Ladakhi stew)", "Chhurpi cheese", "Tingmo with spicy curry", "Thukpa"],
    budgetDaily: 3500,
    packingMusts: ["Layered thermals", "Diamox for AMS acclimitization", "Sunscreen SPF 50+", "Polarized sunglasses", "Windproof jacket"]
  },
  rishikesh: {
    state: "Uttarakhand",
    bestSeason: "September to April",
    vibe: "Yoga capital, white water rafting, Himalayan tranquility, Beatles cafe",
    topSpots: ["Ganga River Rafting", "Triveni Ghat Evening Aarti", "Beatles Ashram", "Neer Garh Waterfall", "Lakshman Jhula cafes"],
    foods: ["Ayurvedic Thali", "Wood-fired Pizza at Little Buddha", "Garhwali Kafuli", "Fresh Ginger Lemon Honey Tea"],
    budgetDaily: 2000,
    packingMusts: ["Quick-dry activewear", "Yoga pants", "Water shoes or river sandals", "Dry sack", "Biodegradable toiletries"]
  }
};

/**
 * Extract destination key from text
 */
function findDestinationKey(text) {
  if (!text) return null;
  const lower = text.toLowerCase();
  for (const key of Object.keys(DESTINATION_KNOWLEDGE_BASE)) {
    if (lower.includes(key)) return key;
  }
  return null;
}

/**
 * 1. AI Travel Copilot Conversational Chat Response
 */
async function generateTravelChatResponse({ message, history = [], context = {}, destination = "" }) {
  const systemInstruction = `You are "TravelMate AI" — an enthusiastic, ultra-smart, and friendly travel copilot built for India and worldwide tourism.
Your role:
- Provide actionable, well-formatted travel advice with emojis, bold highlights, and bullet points.
- Give concrete recommendations for itineraries, budget tips, stays, food spots, packing essentials, best seasons, and hidden gems.
- Keep answers engaging, crisp, well-structured, and helpful.
- If asked about budget, break it down clearly in INR (₹).
- When appropriate, encourage users to check TravelMate's Smart Planner, Hotels, or Interactive Map.`;

  // Try live Gemini first
  const geminiPrompt = `User conversation history: ${JSON.stringify(history.slice(-4))}
Context: ${JSON.stringify(context)}
User Message: "${message}"

Respond concisely and nicely in Markdown format.`;

  const geminiResponse = await callGeminiAPI(geminiPrompt, systemInstruction);
  if (geminiResponse) {
    return {
      reply: geminiResponse,
      provider: "gemini-ai",
      model: GEMINI_MODEL
    };
  }

  // Smart Heuristic AI Synthesis
  const destKey = findDestinationKey(message) || findDestinationKey(destination) || "manali";
  const destInfo = DESTINATION_KNOWLEDGE_BASE[destKey] || DESTINATION_KNOWLEDGE_BASE.manali;
  const capitalDest = destKey.charAt(0).toUpperCase() + destKey.slice(1);
  const lowerMsg = (message || "").toLowerCase();

  let reply = "";

  if (lowerMsg.includes("pack") || lowerMsg.includes("packing") || lowerMsg.includes("what to wear")) {
    reply = `### 🎒 AI Smart Packing Guide for **${capitalDest}** (${destInfo.state})
    
Here are your curated packing essentials based on climate and local terrain:

* **🧥 Clothing & Layers:** ${destInfo.packingMusts.slice(0, 3).join(", ")}
* **👟 Footwear:** Comfortable grip walking shoes + breathable socks
* **🧴 Skincare & Health:** High SPF sunscreen, lip balm, personal hydration flask, basic first-aid kit
* **📱 Tech & Gear:** Portable power bank (20,000mAh), universal adapter, camera with extra SD card
* **💡 Pro Tip:** *"${destInfo.vibe.split(",")[0]} requires lightweight layering — dress in breathable fabrics you can easily adjust throughout the day."*`;
  } else if (lowerMsg.includes("budget") || lowerMsg.includes("cost") || lowerMsg.includes("expense") || lowerMsg.includes("how much")) {
    const dailyEst = destInfo.budgetDaily;
    reply = `### 💰 AI Budget Breakdown for **${capitalDest}**

Here is an estimated budget for a comfortable trip:

| Expense Category | Budget Traveler (₹/day) | Standard / Mid-Range (₹/day) |
| :--- | :--- | :--- |
| 🏨 **Stay / Hotel** | ₹800 – ₹1,200 (Hostel/Homestay) | ₹2,200 – ₹4,000 (3★ Resort/Hotel) |
| 🍽️ **Food & Cafes** | ₹500 – ₹800 (Local spots) | ₹1,200 – ₹1,800 (Famous Diners) |
| 🛺 **Local Transit** | ₹300 – ₹600 (Shared/Buses) | ₹1,000 – ₹1,800 (Private Cab/Scooter) |
| 🎟️ **Activities & Entry** | ₹200 – ₹500 | ₹600 – ₹1,500 |
| **Total Per Day** | **~₹1,800 – ₹2,500 / person** | **~₹4,500 – ₹6,500 / person** |

✨ **AI Money-Saving Hack:** Book stays 2–3 weeks in advance, rent a scooter for local transit, and eat breakfast at regional bakeries/street stalls!`;
  } else if (lowerMsg.includes("food") || lowerMsg.includes("eat") || lowerMsg.includes("dish") || lowerMsg.includes("restaurant")) {
    reply = `### 🍽️ Must-Try Culinary Delights in **${capitalDest}**

Indulge in these authentic regional flavors:

${destInfo.foods.map((food, idx) => `* **${idx + 1}. ${food}** — Classic local favorite with unforgettable flavors.`).join("\n")}

🌟 **AI Dining Tip:** Head towards local old-quarter bazaars and highly-rated family diners rather than commercial highways for the most authentic taste!`;
  } else if (lowerMsg.includes("best time") || lowerMsg.includes("when to visit") || lowerMsg.includes("weather") || lowerMsg.includes("season")) {
    reply = `### ⛅ Best Time to Visit **${capitalDest}**

* **Peak Season:** **${destInfo.bestSeason}**
* **Atmosphere:** ${destInfo.vibe}
* **Weather Insight:** Pleasant sightseeing weather with clear skies during peak months.
* **Crowd Meter:** 🟡 Moderate to High during holiday weekends and festive periods.

💡 **AI Recommendation:** If you prefer serene vibes and discounted hotel rates, target shoulder season (right before peak season begins)!`;
  } else if (lowerMsg.includes("itinerary") || lowerMsg.includes("plan") || lowerMsg.includes("day") || lowerMsg.includes("days")) {
    reply = `### 🪄 AI Curated 3-Day Highlight Plan for **${capitalDest}**

* **Day 1 — Arrival & Local Vibe:**
  * 🌅 *Morning:* Arrive, check into your stay, and enjoy local tea & breakfast.
  * 🏛️ *Afternoon:* Visit **${destInfo.topSpots[0] || "City Center"}** and explore local heritage.
  * 🌆 *Evening:* Stroll through local markets and savor **${destInfo.foods[0] || "local cuisine"}**.

* **Day 2 — Adventure & Scenic Marvels:**
  * 🌄 *Morning:* Early departure to **${destInfo.topSpots[1] || "Scenic Viewpoint"}** for breathtaking sunrise views.
  * 📸 *Afternoon:* Excursion to **${destInfo.topSpots[2] || "Nature Trails"}**; capture stunning photographs.
  * ☕ *Evening:* Relax at iconic cafes and enjoy sunset views.

* **Day 3 — Culture, Souvenirs & Farewell:**
  * 🌿 *Morning:* Visit **${destInfo.topSpots[3] || "Ancient Temple/Monastery"}**.
  * 🛍️ *Afternoon:* Souvenir shopping for local handicrafts and regional delicacies.
  * 🚗 *Evening:* Departure with unforgettable memories!

👉 *Want full customized day-by-day timings and cost calculator? Use our [Smart AI Planner](/planner)!*`;
  } else {
    reply = `### 👋 Hello Traveler! I am your **TravelMate AI Copilot** 🌍

I can help you craft the perfect holiday to **${capitalDest}** and dozens of other incredible destinations!

Here are some cool things you can ask me:
* 🗺️ *"Generate a 4-day budget itinerary for ${capitalDest}"*
* 🎒 *"What should I pack for a monsoon trip?"*
* 💰 *"How much will a 5-day trip to Goa cost for 2 people?"*
* 🍲 *"What are the top 5 street foods in Jaipur?"*
* 🏔️ *"Suggest hidden gems and adventure spots in Himachal"*

What destination or trip are you dreaming of today?`;
  }

  return {
    reply,
    provider: "smart-engine",
    model: "travelmate-intelligent-nlp"
  };
}

/**
 * 2. Generative AI Custom Itinerary Generator
 */
async function generateAIItinerary({
  destination = "Manali",
  duration = 3,
  travelers = 2,
  budget = 15000,
  travelStyle = "Balanced",
  pace = "Moderate",
  dietary = "All",
  interests = ["Nature", "Sightseeing"],
  prompt = ""
}) {
  const days = Math.max(1, Math.min(Number(duration) || 3, 10));
  const numTravelers = Math.max(1, Number(travelers) || 2);
  const totalBudget = Number(budget) || 15000;

  const destKey = findDestinationKey(destination) || findDestinationKey(prompt) || "manali";
  const destInfo = DESTINATION_KNOWLEDGE_BASE[destKey] || {
    state: "India",
    bestSeason: "October to April",
    vibe: "Sightseeing, culture, nature and relaxation",
    topSpots: [`${destination} Landmark`, `${destination} Viewpoint`, `${destination} Cultural Center`, `${destination} Market`],
    foods: ["Regional Specialty Thali", "Local Street Snacks", "Heritage Desserts"],
    budgetDaily: 2500,
    packingMusts: ["Comfortable clothing", "Sunscreen", "Walking shoes", "Power bank"]
  };

  const capDest = destination.charAt(0).toUpperCase() + destination.slice(1);

  // Try calling Gemini API for true dynamic AI plan
  const geminiPrompt = `You are an expert AI Travel Planner. Generate a JSON response for a customized trip to ${capDest}.
Trip Details:
- Duration: ${days} days
- Travelers: ${numTravelers}
- Total Budget: ₹${totalBudget} INR
- Travel Style: ${travelStyle}
- Pace: ${pace}
- Dietary Preference: ${dietary}
- Interests: ${interests.join(", ")}
- Custom Instructions: ${prompt || "None"}

Respond strictly with valid JSON conforming to this schema:
{
  "trip_title": "String",
  "tagline": "String",
  "theme": "String",
  "days": [
    {
      "day_number": 1,
      "day_title": "String",
      "morning": "String",
      "afternoon": "String",
      "evening": "String",
      "highlight": "String",
      "recommended_meal": "String",
      "estimated_cost": 1200
    }
  ],
  "cost_breakdown": {
    "stay": 4000,
    "food": 3000,
    "activities": 2000,
    "transport": 2500,
    "misc": 1000,
    "total": 12500,
    "per_person": 6250
  },
  "ai_insider_tips": ["Tip 1", "Tip 2", "Tip 3"],
  "packing_highlights": ["Item 1", "Item 2", "Item 3", "Item 4"],
  "best_time_to_visit": "String"
}`;

  const geminiText = await callGeminiAPI(geminiPrompt, "Output ONLY valid JSON without markdown wrapping if possible.");
  if (geminiText) {
    try {
      const cleanJson = geminiText.replace(/```json/gi, "").replace(/```/g, "").trim();
      const parsed = JSON.parse(cleanJson);
      if (parsed.days && parsed.days.length) {
        return {
          ...parsed,
          provider: "gemini-ai",
          destination: capDest,
          duration_days: days,
          travelers: numTravelers
        };
      }
    } catch (e) {
      console.warn("Could not parse Gemini JSON response, falling back to smart engine:", e.message);
    }
  }

  // Fallback intelligent itinerary synthesis
  const daysArray = [];
  const spots = destInfo.topSpots;
  let runningCost = 0;

  for (let i = 1; i <= days; i++) {
    const spot1 = spots[(i * 2 - 2) % spots.length];
    const spot2 = spots[(i * 2 - 1) % spots.length];
    const food = destInfo.foods[(i - 1) % destInfo.foods.length];

    let morning = "";
    let afternoon = "";
    let evening = "";
    let dayTitle = "";

    if (i === 1) {
      dayTitle = "Arrival, Acclimatization & Heritage Orientation";
      morning = `09:30 AM – Check-in, relax with welcome refreshments and settle into your ${travelStyle.toLowerCase()} accommodation.`;
      afternoon = `02:00 PM – Visit ${spot1} for photography and relaxed orientation.`;
      evening = `07:30 PM – Welcome dinner featuring authentic ${food} in the lively old quarter.`;
    } else if (i === days && days > 1) {
      dayTitle = "Scenic Highlights, Local Markets & Farewell";
      morning = `08:00 AM – Sunrise visit to ${spot1} with sweeping panoramic valley views.`;
      afternoon = `01:30 PM – Souvenir shopping for regional handicrafts, spices and tea at the central bazaar.`;
      evening = `06:30 PM – Farewell dinner enjoying ${food} and relaxed departure logistics.`;
    } else {
      dayTitle = `Deep Exploration: ${spot1} & Adventure Trails`;
      morning = `08:30 AM – Morning excursion to ${spot1}; explore scenic landscape and cultural spots.`;
      afternoon = `02:00 PM – Experience ${spot2} with guided local exploration and photo stops.`;
      evening = `07:00 PM – Evening leisure walk, cafe hopping and dining with ${food}.`;
    }

    const estDayCost = Math.round((destInfo.budgetDaily * 0.45 + (i % 2 === 0 ? 500 : 300)) * numTravelers);
    runningCost += estDayCost;

    daysArray.push({
      day_number: i,
      day_title: `Day ${i} – ${dayTitle}`,
      morning,
      afternoon,
      evening,
      highlight: spot1,
      recommended_meal: food,
      estimated_cost: estDayCost
    });
  }

  const hotelCost = Math.round(destInfo.budgetDaily * 0.8 * (days > 1 ? days - 1 : 1) * Math.ceil(numTravelers / 2));
  const transportCost = Math.round(destInfo.budgetDaily * 0.4 * days * numTravelers);
  const foodCost = Math.round(destInfo.budgetDaily * 0.4 * days * numTravelers);
  const actCost = Math.round(destInfo.budgetDaily * 0.3 * days * numTravelers);
  const miscCost = Math.round(500 * days * numTravelers);
  const totalCost = hotelCost + transportCost + foodCost + actCost + miscCost;

  return {
    trip_title: `${capDest} ${travelStyle} Escape: ${days}-Day AI Curated Itinerary`,
    tagline: `An exclusively tailored journey designed for ${numTravelers} traveler(s) focusing on ${interests.join(", ")}.`,
    theme: `${travelStyle} & ${interests[0] || "Cultural"} Experience`,
    destination: capDest,
    duration_days: days,
    travelers: numTravelers,
    days: daysArray,
    cost_breakdown: {
      stay: hotelCost,
      food: foodCost,
      activities: actCost,
      transport: transportCost,
      misc: miscCost,
      total: totalCost,
      per_person: Math.round(totalCost / numTravelers)
    },
    ai_insider_tips: [
      `Start your sightseeing by 08:30 AM to beat tourist crowds and get the best golden-hour lighting.`,
      `Carry cash in small denominations for local street food vendors and entry ticket counters.`,
      `Hire verified local guides at major monuments for richer folklore and untold history.`,
      `Ask locals for their favorite diner rather than dining strictly on tourist main roads.`
    ],
    packing_highlights: destInfo.packingMusts,
    best_time_to_visit: destInfo.bestSeason,
    provider: "smart-engine",
    model: "travelmate-itinerary-synthesis"
  };
}

/**
 * 3. AI Dynamic Packing Checklist Generator
 */
async function generateAIPackingList({
  destination = "Manali",
  duration = 3,
  season = "Pleasant",
  travelers = "Solo",
  travelStyle = "Adventure",
  activities = []
}) {
  const destKey = findDestinationKey(destination) || "manali";
  const destInfo = DESTINATION_KNOWLEDGE_BASE[destKey] || DESTINATION_KNOWLEDGE_BASE.manali;
  const capDest = destination.charAt(0).toUpperCase() + destination.slice(1);

  // Try Gemini
  const prompt = `Generate a comprehensive categorized packing checklist for a ${duration}-day ${travelStyle} trip to ${capDest} during ${season} season for ${travelers} traveler(s). Activities: ${activities.join(", ") || "General sightseeing"}.
Return JSON strictly with format:
{
  "destination": "${capDest}",
  "climate_summary": "Short weather summary",
  "categories": [
    {
      "name": "Essentials & Documents",
      "icon": "bi-passport",
      "items": [{"name": "Govt Photo ID", "essential": true, "tip": "Keep digital backup"}]
    },
    {
      "name": "Clothing & Footwear",
      "icon": "bi-tag",
      "items": [{"name": "Thermal Jacket", "essential": true, "tip": "Layering is key"}]
    },
    {
      "name": "Toiletries & Skincare",
      "icon": "bi-droplet",
      "items": [{"name": "Sunscreen SPF 50", "essential": true, "tip": "Reapply every 3 hours"}]
    },
    {
      "name": "Gadgets & Electronics",
      "icon": "bi-phone",
      "items": [{"name": "Power Bank 20000mAh", "essential": true, "tip": "Cold drains batteries"}]
    },
    {
      "name": "Destination Specials & First Aid",
      "icon": "bi-bandaid",
      "items": [{"name": "Motion Sickness Tablets", "essential": false, "tip": "For mountain ghat roads"}]
    }
  ],
  "pro_packing_tips": ["Tip 1", "Tip 2"]
}`;

  const geminiText = await callGeminiAPI(prompt, "Output strictly valid JSON.");
  if (geminiText) {
    try {
      const cleanJson = geminiText.replace(/```json/gi, "").replace(/```/g, "").trim();
      const parsed = JSON.parse(cleanJson);
      if (parsed.categories && parsed.categories.length) {
        return { ...parsed, provider: "gemini-ai" };
      }
    } catch (e) {
      console.warn("Gemini packing JSON parse failed:", e.message);
    }
  }

  // Heuristic Fallback
  return {
    destination: capDest,
    climate_summary: `${capDest} is known for ${destInfo.vibe}. Best visited during ${destInfo.bestSeason}.`,
    categories: [
      {
        name: "Essentials & Documents",
        icon: "bi-card-checklist",
        items: [
          { name: "Government Photo ID / Aadhaar / Passport", essential: true, tip: "Carry originals + 2 xerox copies" },
          { name: "Hotel & Transit Booking Confirmations", essential: true, tip: "Save offline PDFs on phone" },
          { name: "Emergency Contact List & Health Insurance Card", essential: true, tip: "Keep in wallet" },
          { name: "Debit/Credit Cards + Emergency Cash (₹3,000 in 100/500 notes)", essential: true, tip: "ATMs in hills/remote spots may run dry" }
        ]
      },
      {
        name: "Clothing & Weather Gear",
        icon: "bi-bag",
        items: [
          { name: `${duration + 1}x Breathable Outfits / Light Cottons / Activewear`, essential: true, tip: "Pack wrinkle-free fabrics" },
          { name: destInfo.packingMusts[0] || "Light Jacket or Fleece", essential: true, tip: "Crucial for early mornings/evenings" },
          { name: "Comfortable Walking Shoes with sturdy traction", essential: true, tip: "Break them in before trip" },
          { name: "Comfortable Sleepwear & extra pair of socks", essential: false, tip: "Soft cotton" },
          { name: "Sun Hat / Cap & UV-blocking Sunglasses", essential: true, tip: "Protects against high UV glare" }
        ]
      },
      {
        name: "Toiletries & Self-Care",
        icon: "bi-droplet-half",
        items: [
          { name: "Broad Spectrum Sunscreen (SPF 50+)", essential: true, tip: "Prevents high-altitude or beach sunburn" },
          { name: "Hydrating Lip Balm & Moisturizer", essential: true, tip: "Keeps skin soft and protected" },
          { name: "Travel Toothbrush, Paste & Mini Shampoos", essential: true, tip: "Use reusable silicone travel bottles" },
          { name: "Hand Sanitizer & Pocket Wet Wipes", essential: true, tip: "Handy during road trips & food stalls" }
        ]
      },
      {
        name: "Electronics & Gadgets",
        icon: "bi-battery-charging",
        items: [
          { name: "High Capacity Power Bank (10,000–20,000 mAh)", essential: true, tip: "GPS navigation drains batteries quickly" },
          { name: "Smartphone Chargers + Extra Type-C/Lightning Cable", essential: true, tip: "Keep one in daypack" },
          { name: "Earphones / Headphones for travel", essential: false, tip: "Noise-cancelling is great for flights/buses" },
          { name: "Waterproof Mobile Pouch", essential: false, tip: "Must for rain, water sports or snow" }
        ]
      },
      {
        name: "Health, Medicine & Destination Specials",
        icon: "bi-heart-pulse",
        items: [
          { name: "Personal First Aid (Paracetamol, Band-aids, Antacid, ORS sachets)", essential: true, tip: "Essential for quick relief" },
          { name: "Motion Sickness Pills (Avomine / Ondansetron)", essential: true, tip: "Take 30 mins before mountain curves" },
          { name: "Mosquito Repellent Cream / Spray", essential: false, tip: "Useful for nature and forest areas" },
          { name: "Compact Foldable Daypack (15-20L)", essential: true, tip: "Carry during daytime sightseeing" }
        ]
      }
    ],
    pro_packing_tips: [
      "Use the 'Army Roll' technique for clothes to save 40% luggage space and prevent wrinkles.",
      "Always pack 1 complete change of clothes and vital meds in your cabin carry-on in case main luggage is delayed.",
      "Download offline Google Maps and TravelMate pages before traveling through low-network valleys."
    ],
    provider: "smart-engine"
  };
}

/**
 * 4. AI Destination Insights & Sentiment Synthesis
 */
async function generateAIDestinationInsights({ destinationName = "Manali", category = "Adventure", location = "India", description = "" }) {
  const destKey = findDestinationKey(destinationName) || "manali";
  const info = DESTINATION_KNOWLEDGE_BASE[destKey];

  // Try Gemini
  const prompt = `Provide an exciting, concise AI Travel Analysis for destination: "${destinationName}" (${location}, Category: ${category}).
Return strictly valid JSON format:
{
  "ai_tagline": "A punchy catchy sentence",
  "traveler_sentiment": "94% Positive – Loved for scenic panoramas and vibrant cafes",
  "best_months": "October to June",
  "ideal_trip_duration": "3 to 5 Days",
  "top_3_highlights": ["Highlight 1", "Highlight 2", "Highlight 3"],
  "ai_insider_secret": "A secret or lesser-known tip about this destination",
  "budget_rating": "Moderate / ₹2,500 per day",
  "safety_score": "9.2/10 – Very Safe for Solo & Family Travelers"
}`;

  const geminiText = await callGeminiAPI(prompt, "Output strictly valid JSON.");
  if (geminiText) {
    try {
      const cleanJson = geminiText.replace(/```json/gi, "").replace(/```/g, "").trim();
      const parsed = JSON.parse(cleanJson);
      if (parsed.ai_tagline) return { ...parsed, provider: "gemini-ai" };
    } catch (e) {
      console.warn("Gemini destination insights parse failed:", e.message);
    }
  }

  // Fallback
  return {
    ai_tagline: info ? `Experience ${info.vibe.toLowerCase()} in ${destinationName}` : `Discover the magical sights and culture of ${destinationName}`,
    traveler_sentiment: "96% Positive – Highly recommended by recent travelers for scenery, food, and hospitality.",
    best_months: info ? info.bestSeason : "October to March",
    ideal_trip_duration: "3 to 5 Days",
    top_3_highlights: info ? info.topSpots.slice(0, 3) : ["Scenic Viewpoints", "Heritage Landmarks", "Local Food Markets"],
    ai_insider_secret: info
      ? `Try ${info.foods[0]} in the local old quarter and take a morning walk before 8:00 AM for uncrowded photos.`
      : `Visit early morning for peaceful sightseeing and breathtaking photography lighting.`,
    budget_rating: info ? `Approx. ₹${info.budgetDaily} / day per person` : "₹2,200 – ₹3,500 / day",
    safety_score: "9.4/10 – Friendly locals, well-marked tourist routes and safe hospitality",
    provider: "smart-engine"
  };
}

module.exports = {
  generateTravelChatResponse,
  generateAIItinerary,
  generateAIPackingList,
  generateAIDestinationInsights
};
