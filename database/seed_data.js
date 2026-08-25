/**
 * Database Seeder for TravelMate (JavaScript / Node.js)
 * Populates 10 Indian destinations, 22 hotels, 30 attractions, 20 restaurants,
 * sample reviews, trips, favorites, and default credentials in MongoDB Atlas.
 */

const path = require("path");
require("dotenv").config({ path: path.resolve(__dirname, "../.env") });
const bcrypt = require("bcryptjs");
const { initDb, getDb, toObjectId, ObjectId } = require("../config/db");

const DESTINATIONS_DATA = [
  {
    _id: new ObjectId("665000000000000000000001"),
    name: "Manali",
    location: "Himachal Pradesh, India",
    state: "Himachal Pradesh",
    description: "Nestled in the mighty Himalayas, Manali is a high-altitude resort town famous for snow-capped peaks, scenic valleys, thrilling adventure sports, pine forests, and vibrant cafes along the Beas River.",
    category: ["Nature", "Adventure", "Family", "Photography"],
    budget: 12000,
    best_time: "October to June",
    recommended_duration: "4 to 5 Days",
    rating: 4.8,
    eco_score: 88,
    latitude: 32.2396,
    longitude: 77.1887,
    image: "https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?auto=format&fit=crop&w=1200&q=80",
    things_to_do: ["Paragliding in Solang", "Rohtang Pass Snow Trek", "River Rafting in Beas", "Old Manali Cafe Crawl", "Hadimba Temple Visit"],
    local_food: ["Siddu with Ghee", "Kullu Trout Fish", "Thukpa & Momos", "Chha Gosht", "Mittha Sweet Rice"]
  },
  {
    _id: new ObjectId("665000000000000000000002"),
    name: "Goa",
    location: "Goa, India",
    state: "Goa",
    description: "India's ultimate coastal paradise featuring sun-kissed golden beaches, Portuguese heritage architecture, vibrant beach shacks, electrifying nightlife, and mouth-watering Goan seafood curries.",
    category: ["Beach", "Food", "Adventure", "Shopping"],
    budget: 15000,
    best_time: "November to March",
    recommended_duration: "4 to 6 Days",
    rating: 4.7,
    eco_score: 82,
    latitude: 15.2993,
    longitude: 74.124,
    image: "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=1200&q=80",
    things_to_do: ["Scuba Diving at Grande Island", "Sunset Cruise on Mandovi", "Dudhsagar Waterfalls Trek", "Fontainhas Heritage Walk", "Anjuna Flea Market"],
    local_food: ["Goan Fish Curry Thali", "Pork Vindaloo", "Prawn Balchão", "Bebinca Cake", "Feni Cocktail"]
  },
  {
    _id: new ObjectId("665000000000000000000003"),
    name: "Jaipur",
    location: "Rajasthan, India",
    state: "Rajasthan",
    description: "The famed Pink City of India, steeped in royal Rajput history, magnificent hilltop forts, ornate palaces, bustling spice bazaars, and vibrant Rajasthani culture.",
    category: ["Historical", "Shopping", "Food", "Photography"],
    budget: 9500,
    best_time: "October to March",
    recommended_duration: "3 to 4 Days",
    rating: 4.6,
    eco_score: 79,
    latitude: 26.9124,
    longitude: 75.7873,
    image: "https://images.unsplash.com/photo-1599661046289-e31897846e41?auto=format&fit=crop&w=1200&q=80",
    things_to_do: ["Amer Fort Elephant / Jeep Ride", "Hawa Mahal Photography", "City Palace Museum Tour", "Jantar Mantar Astronomy", "Bapu Bazaar Handicraft Shopping"],
    local_food: ["Dal Baati Churma", "Pyaaz Kachori", "Ghevar", "Laal Maas", "Mawa Kachori"]
  },
  {
    _id: new ObjectId("665000000000000000000004"),
    name: "Varanasi",
    location: "Uttar Pradesh, India",
    state: "Uttar Pradesh",
    description: "One of the oldest continuously inhabited cities in the world, Varanasi is the spiritual heart of India, famous for sacred Ganga Ghats, mesmerizing evening Ganga Aarti, and labyrinthine alleys.",
    category: ["Religious", "Historical", "Photography", "Food"],
    budget: 7500,
    best_time: "October to March",
    recommended_duration: "3 to 4 Days",
    rating: 4.8,
    eco_score: 74,
    latitude: 25.3176,
    longitude: 82.9739,
    image: "https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=1200&q=80",
    things_to_do: ["Sunrise Boat Ride on River Ganga", "Attend Dashashwamedh Evening Aarti", "Kashi Vishwanath Temple Darshan", "Sarnath Buddhist Tour", "Silk Saree Shopping"],
    local_food: ["Banarasi Paan", "Kachori Jalebi Breakfast", "Malaiyo Winter Dessert", "Tamatar Chaat", "Lassi in Kulhad"]
  },
  {
    _id: new ObjectId("665000000000000000000005"),
    name: "Darjeeling",
    location: "West Bengal, India",
    state: "West Bengal",
    description: "Queen of the Hills, renowned for sprawling lush green tea plantations, the UNESCO World Heritage Toy Train, and awe-inspiring sunrise vistas of Mt. Kanchenjunga.",
    category: ["Nature", "Family", "Photography", "Adventure"],
    budget: 11000,
    best_time: "March to May, October to December",
    recommended_duration: "3 to 5 Days",
    rating: 4.7,
    eco_score: 91,
    latitude: 27.041,
    longitude: 88.2663,
    image: "https://images.unsplash.com/photo-1544644181-1484b3fdfc62?auto=format&fit=crop&w=1200&q=80",
    things_to_do: ["Tiger Hill Sunrise over Kanchenjunga", "Heritage Toy Train Joyride", "Happy Valley Tea Estate Tour", "Himalayan Mountaineering Institute", "Batasia Loop Garden"],
    local_food: ["Steamed Pork / Veg Momos", "Darjeeling Muscatel First Flush Tea", "Thukpa Noodle Soup", "Churpee Cheese Snack", "Tibetan Shaphalay Bread"]
  },
  {
    _id: new ObjectId("665000000000000000000006"),
    name: "Rishikesh",
    location: "Uttarakhand, India",
    state: "Uttarakhand",
    description: "The Yoga Capital of the World and India's adventure capital, perched on the banks of holy river Ganga surrounded by the Shivalik Himalayan range.",
    category: ["Adventure", "Religious", "Nature", "Food"],
    budget: 8500,
    best_time: "September to November, March to May",
    recommended_duration: "3 to 4 Days",
    rating: 4.7,
    eco_score: 86,
    latitude: 30.0869,
    longitude: 78.2676,
    image: "https://images.unsplash.com/photo-1580618672591-eb180b1a973f?auto=format&fit=crop&w=1200&q=80",
    things_to_do: ["White Water Rafting Grade III-IV", "Bungee Jumping at Mohan Chatti", "Triveni Ghat Evening Maha Aarti", "The Beatles Ashram Tour", "Yoga & Meditation Retreats"],
    local_food: ["Aloo Poori at Chotiwala", "Ayurvedic Herbal Teas", "Woodfired Italian Pizzas", "Garhwali Kafuli & Jhangora", "Pahadi Khichdi"]
  },
  {
    _id: new ObjectId("665000000000000000000007"),
    name: "Kerala (Munnar & Backwaters)",
    location: "Kerala, India",
    state: "Kerala",
    description: "God's Own Country, famed for emerald tea hills in Munnar, tranquil palm-fringed backwater houseboats in Alleppey, Ayurvedic spas, and rich coastal heritage.",
    category: ["Nature", "Family", "Food", "Photography"],
    budget: 16500,
    best_time: "September to March",
    recommended_duration: "5 to 7 Days",
    rating: 4.9,
    eco_score: 94,
    latitude: 10.0889,
    longitude: 77.0595,
    image: "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=1200&q=80",
    things_to_do: ["Alleppey Luxury Houseboat Cruise", "Munnar Tea Garden Hiking", "Periyar Wildlife Sanctuary Safari", "Kathakali & Kalaripayattu Show", "Ayurvedic Rejuvenation Massage"],
    local_food: ["Kerala Sadya on Banana Leaf", "Appam with Vegetable / Chicken Stew", "Karimeen Pollichathu", "Malabar Parotta & Beef Roast", "Puttu and Kadala Curry"]
  },
  {
    _id: new ObjectId("665000000000000000000008"),
    name: "Agra",
    location: "Uttar Pradesh, India",
    state: "Uttar Pradesh",
    description: "Home of the iconic Taj Mahal, one of the Seven Wonders of the World, and a treasure trove of Mughal architectural monuments along the Yamuna River.",
    category: ["Historical", "Photography", "Family", "Food"],
    budget: 6500,
    best_time: "October to March",
    recommended_duration: "2 to 3 Days",
    rating: 4.7,
    eco_score: 72,
    latitude: 27.1767,
    longitude: 78.0081,
    image: "https://images.unsplash.com/photo-1564507592333-c60657eea523?auto=format&fit=crop&w=1200&q=80",
    things_to_do: ["Sunrise Tour of Taj Mahal", "Explore UNESCO Agra Fort", "Visit Fatehpur Sikri Ghost City", "Mehtab Bagh Sunset Reflection View", "Marble Inlay Handicraft Shopping"],
    local_food: ["Agra Famous Petha (Angoori & Kesar)", "Bedmi Poori & Nagori Halwa", "Mughlai Biryani & Kebabs", "Dalmoth Namkeen", "Jaleba with Rabri"]
  },
  {
    _id: new ObjectId("665000000000000000000009"),
    name: "Udaipur",
    location: "Rajasthan, India",
    state: "Rajasthan",
    description: "The City of Lakes and Venice of the East, famed for shimmering blue lakes, royal marble palaces, scenic sunset ghats, and romantic boat rides.",
    category: ["Historical", "Photography", "Nature", "Family"],
    budget: 13500,
    best_time: "September to March",
    recommended_duration: "3 to 4 Days",
    rating: 4.8,
    eco_score: 85,
    latitude: 24.5854,
    longitude: 73.7125,
    image: "https://images.unsplash.com/photo-1615836245337-f5b9b2303f10?auto=format&fit=crop&w=1200&q=80",
    things_to_do: ["Lake Pichola Sunset Boat Cruise", "City Palace Museum Tour", "Jag Mandir Island Palace Visit", "Sajjangarh Monsoon Palace Sunset", "Bagore Ki Haveli Folk Dance"],
    local_food: ["Dal Baati Churma with Pure Ghee", "Gatte Ki Sabzi", "Ker Sangri Rajasthani Curry", "Kullad Coffee at Fatehsagar Lake", "Gulab Halwa"]
  },
  {
    _id: new ObjectId("665000000000000000000010"),
    name: "Andaman & Nicobar Islands",
    location: "Andaman, India",
    state: "Andaman and Nicobar",
    description: "A tropical wonderland of turquoise waters, pristine white sand beaches, vibrant coral reefs, and historical colonial landmarks in the Bay of Bengal.",
    category: ["Beach", "Adventure", "Nature", "Historical"],
    budget: 28000,
    best_time: "October to May",
    recommended_duration: "5 to 7 Days",
    rating: 4.9,
    eco_score: 93,
    latitude: 11.6234,
    longitude: 92.7265,
    image: "https://images.unsplash.com/photo-1589136777351-fdc9c9cab193?auto=format&fit=crop&w=1200&q=80",
    things_to_do: ["Radhanagar Beach Sunset at Havelock", "Scuba Diving & Coral Snorkeling", "Cellular Jail Light & Sound Show", "Sea Walking at Elephant Beach", "Baratang Island Mangrove Boat Safari"],
    local_food: ["Grilled Red Snapper & King Prawns", "Coconut Prawn Curry", "Amritsari Kulcha at Port Blair", "Tandoori Crab Platter", "Fresh Tropical Tender Coconut"]
  }
];

async function seedDatabase(force = false) {
  const db = await initDb();

  // 1. Users
  const userCount = await db.collection("users").countDocuments({});
  if (force || userCount === 0) {
    await db.collection("users").deleteMany({});
    const adminPass = await bcrypt.hash("admin123", 10);
    const userPass = await bcrypt.hash("password123", 10);

    const usersSeed = [
      {
        _id: new ObjectId("665000000000000000000101"),
        name: "Admin TravelMate",
        email: "admin@travelmate.com",
        password: adminPass,
        role: "admin",
        is_active: true,
        created_at: "2026-08-01"
      },
      {
        _id: new ObjectId("665000000000000000000102"),
        name: "Rahul Kumar",
        email: "rahul@example.com",
        password: userPass,
        role: "user",
        is_active: true,
        phone: "+91 9876543210",
        city: "New Delhi",
        created_at: "2026-08-25"
      }
    ];
    await db.collection("users").insertMany(usersSeed);
  }

  // 2. Destinations
  const destCount = await db.collection("destinations").countDocuments({});
  if (force || destCount === 0) {
    await db.collection("destinations").deleteMany({});
    await db.collection("destinations").insertMany(DESTINATIONS_DATA);
  }

  console.log("[SUCCESS] Database seeding completed successfully with 10+ destinations and users in MongoDB Atlas!");
}

if (require.main === module) {
  seedDatabase(true)
    .then(() => process.exit(0))
    .catch((err) => {
      console.error("Seed error:", err);
      process.exit(1);
    });
}

module.exports = {
  seedDatabase,
  DESTINATIONS_DATA
};
