/**
 * Recommendation & Day-Wise Itinerary Generation Service for TravelMate (JavaScript)
 * Heuristic rule-based matching engine for student hackathon innovation.
 */

const { getDb, toObjectId } = require("../config/db");

/**
 * Returns ranked smart destination recommendations based on user criteria
 */
async function getSmartRecommendations({
  interests = [],
  budget = null,
  duration = 3,
  currentDestId = null,
  limit = 4
} = {}) {
  const db = getDb();
  let query = {};
  if (currentDestId) {
    query["_id"] = { $ne: toObjectId(currentDestId) };
  }

  const allDestinations = await db.collection("destinations").find(query).toArray();
  if (!allDestinations.length) return [];

  const scored = allDestinations.map((dest) => {
    let score = 0;
    const destCategories = Array.isArray(dest.category)
      ? dest.category.map((c) => c.toLowerCase())
      : (dest.category || "").toLowerCase().split(",").map((c) => c.trim());

    // 1. Interest match (+35 pts per matching tag)
    if (interests && interests.length > 0) {
      interests.forEach((interest) => {
        const intLower = interest.toLowerCase().trim();
        if (destCategories.some((c) => c.includes(intLower) || intLower.includes(c))) {
          score += 35;
        }
      });
    }

    // 2. Budget compatibility
    if (budget && dest.budget) {
      const destBudget = Number(dest.budget);
      const userBudget = Number(budget);
      if (userBudget >= destBudget) {
        score += 25; // comfortably fits
      } else if (userBudget >= destBudget * 0.75) {
        score += 15; // stretch fit
      }
    }

    // 3. Base rating score
    const rating = Number(dest.rating) || 4.0;
    score += rating * 6; // up to 30 pts

    // 4. Eco score bonus
    const ecoScore = Number(dest.eco_score) || 75;
    score += (ecoScore / 100) * 10; // up to 10 pts

    return { ...dest, matchScore: Math.round(score) };
  });

  scored.sort((a, b) => b.matchScore - a.matchScore);
  return scored.slice(0, limit);
}

/**
 * Generates a realistic, day-wise itinerary with morning, afternoon, evening activities
 */
async function generateDayWiseItinerary(destId, durationDays = 3, travelers = 2, interests = [], totalBudget = 10000) {
  const db = getDb();
  const dest = await db.collection("destinations").findOne({ _id: toObjectId(destId) });
  if (!dest) return null;

  const destIdStr = String(dest._id);
  const destIdMatch = { $in: [destIdStr, toObjectId(destIdStr)] };

  const attractions = await db.collection("attractions").find({ destination_id: destIdMatch }).toArray();
  const hotels = await db.collection("hotels").find({ destination_id: destIdMatch }).toArray();
  const restaurants = await db.collection("restaurants").find({ destination_id: destIdMatch }).toArray();

  const days = Math.max(1, Math.min(Number(durationDays) || 3, 10));
  const numTravelers = Math.max(1, Number(travelers) || 2);

  // Pick top hotel
  const hotel = hotels.length > 0 ? hotels[0] : { name: "Comfortable City Stay", price_per_night: 2200 };
  const hotelNightly = Number(hotel.price_per_night) || 2200;

  const itineraryDays = [];
  let totalAttractionFees = 0;
  let totalFoodCost = 0;

  for (let i = 0; i < days; i++) {
    const dayNum = i + 1;
    const att1 = attractions.length > 0 ? attractions[(i * 2) % attractions.length] : null;
    const att2 = attractions.length > 1 ? attractions[(i * 2 + 1) % attractions.length] : null;
    const rest = restaurants.length > 0 ? restaurants[i % restaurants.length] : null;

    let morningDesc = "";
    let afternoonDesc = "";
    let eveningDesc = "";
    let dayCost = 0;

    const restName = rest ? rest.name : "Local Heritage Cafe";
    const restSpecialty = rest && rest.specialty ? `famous for ${rest.specialty}` : "featuring regional culinary delicacies";

    if (dayNum === 1) {
      morningDesc = `09:30 AM – Arrival in ${dest.name}, check-in at ${hotel.name}, relax & unpack.`;
      afternoonDesc = att1
        ? `02:00 PM – Explore ${att1.name}: ${att1.description || "Scenic landmarks and photography points."}`
        : `02:00 PM – Explore city center, local bazaars and historic landmarks.`;
      eveningDesc = `07:30 PM – Delicious welcome dinner at ${restName} (${restSpecialty}).`;
      dayCost = (att1 ? Number(att1.entry_fee || 0) : 0) * numTravelers + 650 * numTravelers;
    } else if (dayNum === days && days > 1) {
      morningDesc = att1
        ? `08:30 AM – Sunrise visit to ${att1.name} with breathtaking scenic views.`
        : `08:30 AM – Morning nature walk and viewpoint exploration.`;
      afternoonDesc = `01:30 PM – Souvenir shopping for local handicrafts, tea & regional snacks at town market.`;
      eveningDesc = `06:00 PM – Farewell meal at ${restName} and departure logistics for journey home.`;
      dayCost = (att1 ? Number(att1.entry_fee || 0) : 0) * numTravelers + 500 * numTravelers;
    } else {
      morningDesc = att1
        ? `09:00 AM – Visit ${att1.name}: ${att1.description || "Enjoy local cultural experience."}`
        : `09:00 AM – Guided heritage walk and local sightseeing.`;
      afternoonDesc = att2
        ? `02:30 PM – Excursion to ${att2.name}: ${att2.description || "Adventure activities & photography."}`
        : `02:30 PM – Outdoor exploration and valley photography points.`;
      eveningDesc = `07:30 PM – Evening leisure walk and dining at ${restName} (${restSpecialty}).`;
      const f1 = att1 ? Number(att1.entry_fee || 0) : 0;
      const f2 = att2 ? Number(att2.entry_fee || 0) : 0;
      dayCost = (f1 + f2) * numTravelers + 750 * numTravelers;
    }

    if (att1) totalAttractionFees += Number(att1.entry_fee || 0) * numTravelers;
    if (att2) totalAttractionFees += Number(att2.entry_fee || 0) * numTravelers;
    totalFoodCost += 700 * numTravelers;

    itineraryDays.push({
      day: dayNum,
      title: `Day ${dayNum} – ${dayNum === 1 ? "Arrival & Orientation" : dayNum === days ? "Highlights & Departure" : "Adventure & Cultural Exploration"}`,
      morning: morningDesc,
      afternoon: afternoonDesc,
      evening: eveningDesc,
      attraction_1: att1 ? att1.name : null,
      attraction_2: att2 ? att2.name : null,
      restaurant: restName,
      estimated_day_cost: dayCost
    });
  }

  const numRooms = Math.ceil(numTravelers / 2);
  const totalHotelCost = hotelNightly * (days - 1 > 0 ? days - 1 : 1) * numRooms;
  const transitCost = Math.round(Number(dest.budget || 5000) * 0.25 * numTravelers);
  const miscCost = 400 * numTravelers * days;

  const totalEstimatedCost = totalHotelCost + totalAttractionFees + totalFoodCost + transitCost + miscCost;
  const costPerPerson = Math.round(totalEstimatedCost / numTravelers);

  return {
    destination: dest,
    duration_days: days,
    travelers: numTravelers,
    hotel: hotel,
    itinerary_days: itineraryDays,
    cost_breakdown: {
      stay: totalHotelCost,
      activities: totalAttractionFees,
      food: totalFoodCost,
      transport: transitCost,
      misc: miscCost
    },
    estimated_total_cost: totalEstimatedCost,
    cost_per_person: costPerPerson,
    is_budget_friendly: totalEstimatedCost <= (Number(totalBudget) || totalEstimatedCost)
  };
}

module.exports = {
  getSmartRecommendations,
  generateDayWiseItinerary
};
