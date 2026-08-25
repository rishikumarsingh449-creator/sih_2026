"""
Seed data module for TravelMate.
Populates at least 10 rich Indian destinations with attractions, hotels,
restaurants, sample reviews, and default admin and demo user accounts.
"""

from bson import ObjectId
from datetime import datetime
from werkzeug.security import generate_password_hash
from database.db import get_db


DESTINATIONS_DATA = [
    {
        "_id": ObjectId("665000000000000000000001"),
        "name": "Manali",
        "location": "Himachal Pradesh, India",
        "state": "Himachal Pradesh",
        "description": "Nestled in the mighty Himalayas, Manali is a high-altitude resort town famous for snow-capped peaks, scenic valleys, thrilling adventure sports, pine forests, and vibrant cafes along the Beas River.",
        "category": ["Nature", "Adventure", "Family", "Photography"],
        "budget": 8500,
        "best_time": "October to June",
        "recommended_duration": "3 to 5 Days",
        "rating": 4.7,
        "eco_score": 85,
        "latitude": 32.2396,
        "longitude": 77.1887,
        "image": "https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?auto=format&fit=crop&w=1200&q=80",
        "things_to_do": ["Paragliding in Solang", "River Rafting in Beas", "Trekking to Jogini Waterfall", "Snow activities in Rohtang", "Cafe hopping in Old Manali"],
        "local_food": ["Siddu with Ghee", "Trout Fish", "Thukpa & Momos", "Kullu Dham", "Apple Cider"]
    },
    {
        "_id": ObjectId("665000000000000000000002"),
        "name": "Goa",
        "location": "Goa, India",
        "state": "Goa",
        "description": "India's premier coastal haven known for golden sandy beaches, vibrant nightlife, Portuguese colonial architecture, watersports, beach shacks, and delicious Konkani seafood.",
        "category": ["Beach", "Adventure", "Food", "Shopping"],
        "budget": 9500,
        "best_time": "November to February",
        "recommended_duration": "3 to 5 Days",
        "rating": 4.8,
        "eco_score": 78,
        "latitude": 15.2993,
        "longitude": 74.1240,
        "image": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=1200&q=80",
        "things_to_do": ["Scuba Diving & Snorkeling", "Dudhsagar Waterfall Trek", "Sunset Cruise on Mandovi", "Fort Aguada Exploration", "Night Markets in Arpora"],
        "local_food": ["Goan Fish Curry", "Prawn Balchão", "Bebinca", "Pork Vindaloo", "Feni Cocktail"]
    },
    {
        "_id": ObjectId("665000000000000000000003"),
        "name": "Jaipur",
        "location": "Rajasthan, India",
        "state": "Rajasthan",
        "description": "The regal Pink City of Rajasthan, famed for majestic hill forts, ornate royal palaces, rich handicraft bazaars, and vibrant Rajasthani culture and hospitality.",
        "category": ["Historical", "Family", "Shopping", "Food", "Photography"],
        "budget": 7500,
        "best_time": "October to March",
        "recommended_duration": "2 to 4 Days",
        "rating": 4.6,
        "eco_score": 80,
        "latitude": 26.9124,
        "longitude": 75.7873,
        "image": "https://images.unsplash.com/photo-1599661046289-e31897846e41?auto=format&fit=crop&w=1200&q=80",
        "things_to_do": ["Amer Fort Elephant / Jeep Ride", "Hawa Mahal Photography", "Jantar Mantar Astronomical Tour", "Shopping in Johari Bazaar", "Chokhi Dhani Cultural Night"],
        "local_food": ["Dal Baati Churma", "Laal Maas", "Pyaaz Kachori", "Ghevar", "Ker Sangri"]
    },
    {
        "_id": ObjectId("665000000000000000000004"),
        "name": "Varanasi",
        "location": "Uttar Pradesh, India",
        "state": "Uttar Pradesh",
        "description": "One of the world's oldest living cities situated on the holy banks of River Ganga, offering spiritual serenity, mesmerizing evening Ganga Aarti, ancient temples, and winding heritage alleys.",
        "category": ["Religious", "Historical", "Food", "Photography"],
        "budget": 5000,
        "best_time": "October to March",
        "recommended_duration": "2 to 3 Days",
        "rating": 4.7,
        "eco_score": 75,
        "latitude": 25.3176,
        "longitude": 82.9739,
        "image": "https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=1200&q=80",
        "things_to_do": ["Sunrise Boat Ride on Ganges", "Witnessing Dashashwamedh Ghat Aarti", "Kashi Vishwanath Temple Darshan", "Exploring Sarnath Buddhist Relics", "Silk Sari Weaving Tour"],
        "local_food": ["Banarasi Kachori Sabzi", "Malaiyo", "Tamatar Chaat", "Banarasi Paan", "Lassi at Blue Lassi"]
    },
    {
        "_id": ObjectId("665000000000000000000005"),
        "name": "Darjeeling",
        "location": "West Bengal, India",
        "state": "West Bengal",
        "description": "Queen of the Hills in the Eastern Himalayas, globally renowned for aromatic black tea estates, panoramic views of Mt. Kanchenjunga, and the UNESCO World Heritage Toy Train.",
        "category": ["Nature", "Family", "Photography"],
        "budget": 7000,
        "best_time": "March to May, October to December",
        "recommended_duration": "3 to 4 Days",
        "rating": 4.5,
        "eco_score": 88,
        "latitude": 27.0410,
        "longitude": 88.2663,
        "image": "https://images.unsplash.com/photo-1544644181-1484b3fdfc62?auto=format&fit=crop&w=1200&q=80",
        "things_to_do": ["Sunrise at Tiger Hill", "Himalayan Mountaineering Institute Visit", "Darjeeling Himalayan Railway Ride", "Tea Garden Walk & Tasting", "Ghoom Monastery Visit"],
        "local_food": ["Darjeeling First Flush Tea", "Steamed Tibetan Momos", "Thukpa & Tingmo", "Churpee Snacks", "Shaphalay"]
    },
    {
        "_id": ObjectId("665000000000000000000006"),
        "name": "Rishikesh",
        "location": "Uttarakhand, India",
        "state": "Uttarakhand",
        "description": "The Yoga Capital of the World located in the Himalayan foothills along the sacred Ganga, offering white-water rafting, bungee jumping, peaceful ashrams, and spiritual retreats.",
        "category": ["Adventure", "Religious", "Nature"],
        "budget": 6000,
        "best_time": "September to June",
        "recommended_duration": "2 to 4 Days",
        "rating": 4.8,
        "eco_score": 90,
        "latitude": 30.0869,
        "longitude": 78.2676,
        "image": "https://images.unsplash.com/photo-1605649487212-47bdab064df8?auto=format&fit=crop&w=1200&q=80",
        "things_to_do": ["White Water River Rafting (Grade III/IV)", "India's Highest Bungee Jump (83m)", "Riverside Camping & Bonfire", "Beatles Ashram Exploration", "Triveni Ghat Evening Aarti"],
        "local_food": ["Ayurvedic Thali", "Woodfired Italian Pizza", "Pahadi Aloo Ke Gutke", "Chotiwala Traditional Thali", "Masala Chai & Herbal Teas"]
    },
    {
        "_id": ObjectId("665000000000000000000007"),
        "name": "Munnar & Kerala Backwaters",
        "location": "Kerala, India",
        "state": "Kerala",
        "description": "God's Own Country wonderland featuring rolling emerald tea plantations, misty hilltops, wildlife reserves, tranquil palm-fringed backwaters, and traditional kettuvallam houseboats.",
        "category": ["Nature", "Wildlife", "Family", "Food", "Photography"],
        "budget": 11000,
        "best_time": "September to March",
        "recommended_duration": "4 to 6 Days",
        "rating": 4.9,
        "eco_score": 92,
        "latitude": 10.0889,
        "longitude": 77.0595,
        "image": "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=1200&q=80",
        "things_to_do": ["Overnight Houseboat Cruise in Alleppey", "Tea Plantation Safari & Factory Tour", "Spotting Nilgiri Tahr at Eravikulam", "Ayurvedic Spa & Wellness Therapy", "Kathakali & Kalaripayattu Show"],
        "local_food": ["Kerala Sadya on Banana Leaf", "Appam with Ishtu", "Karimeen Pollichathu", "Puttu and Kadala Curry", "Malabar Biryani"]
    },
    {
        "_id": ObjectId("665000000000000000000008"),
        "name": "Agra",
        "location": "Uttar Pradesh, India",
        "state": "Uttar Pradesh",
        "description": "Home to the world-renowned Taj Mahal (one of the Seven Wonders of the World), Agra is steeped in rich Mughal history, monumental forts, royal tombs, and marble craftsmanship.",
        "category": ["Historical", "Family", "Photography"],
        "budget": 4500,
        "best_time": "October to March",
        "recommended_duration": "1 to 2 Days",
        "rating": 4.6,
        "eco_score": 72,
        "latitude": 27.1767,
        "longitude": 78.0081,
        "image": "https://images.unsplash.com/photo-1564507592333-c60657eea523?auto=format&fit=crop&w=1200&q=80",
        "things_to_do": ["Sunrise Taj Mahal Visit", "Agra Fort Heritage Walk", "Fatehpur Sikri Excursion", "Mehtab Bagh Sunset View", "Marble Inlay Art Shopping"],
        "local_food": ["Agra Petha (Angoori, Kesar)", "Bedmi Puri with Aloo", "Mughlai Korma & Kebabs", "Jalebi & Rabdi", "Dalmoth Namkeen"]
    },
    {
        "_id": ObjectId("665000000000000000000009"),
        "name": "Udaipur",
        "location": "Rajasthan, India",
        "state": "Rajasthan",
        "description": "The Venice of the East, famed for serene lakes, lavish island palaces, stunning Rajput architecture, picturesque Ghats, and romantic sunsets over Lake Pichola.",
        "category": ["Historical", "Nature", "Family", "Photography"],
        "budget": 9000,
        "best_time": "September to March",
        "recommended_duration": "3 to 4 Days",
        "rating": 4.8,
        "eco_score": 83,
        "latitude": 24.5854,
        "longitude": 73.7125,
        "image": "https://images.unsplash.com/photo-1615836245337-f5b9b2303f10?auto=format&fit=crop&w=1200&q=80",
        "things_to_do": ["Boat Cruise on Lake Pichola", "City Palace Grand Tour", "Sunset from Sajjangarh Monsoon Palace", "Bagore Ki Haveli Folk Dance", "Jag Mandir Island Visit"],
        "local_food": ["Rajasthani Thali", "Gatte Ki Sabzi", "Mirchi Vada", "Udaipuri Kachori", "Gulab Jamun at Jagdish Chowk"]
    },
    {
        "_id": ObjectId("665000000000000000000010"),
        "name": "Andaman & Nicobar Islands",
        "location": "Andaman & Nicobar Islands, India",
        "state": "Andaman & Nicobar",
        "description": "An exotic tropical paradise in the Bay of Bengal boasting crystal-clear turquoise waters, white sand beaches, untouched coral reefs, rainforests, and historic colonial landmarks.",
        "category": ["Beach", "Adventure", "Wildlife", "Photography"],
        "budget": 18000,
        "best_time": "October to May",
        "recommended_duration": "5 to 7 Days",
        "rating": 4.9,
        "eco_score": 94,
        "latitude": 11.7401,
        "longitude": 92.6586,
        "image": "https://images.unsplash.com/photo-1589136777351-fdc9c9cab193?auto=format&fit=crop&w=1200&q=80",
        "things_to_do": ["Scuba Diving at Havelock Island", "Radhanagar Beach Sunset", "Cellular Jail Light & Sound Show", "Snorkeling at Elephant Beach", "Sea Walking at North Bay Island"],
        "local_food": ["Grilled Lobster & Crab", "Coconut Prawn Curry", "Amritsari Kulcha at Port Blair", "Fresh Tropical Fruits", "Fish Tikka"]
    }
]


ATTRACTIONS_DATA = [
    # Manali
    {
        "destination_id": "665000000000000000000001",
        "name": "Solang Valley",
        "description": "Adventure hub offering paragliding, zorbing, ATV rides, and winter ski slopes.",
        "category": "Adventure",
        "entry_fee": 500,
        "image": "https://images.unsplash.com/photo-1580618672591-eb180b1a973f?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "3-4 Hours"
    },
    {
        "destination_id": "665000000000000000000001",
        "name": "Hadimba Temple",
        "description": "Ancient 16th-century wooden temple surrounded by towering deodar cedar trees.",
        "category": "Historical",
        "entry_fee": 50,
        "image": "https://images.unsplash.com/photo-1605649487212-47bdab064df8?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "1-2 Hours"
    },
    {
        "destination_id": "665000000000000000000001",
        "name": "Jogini Waterfalls",
        "description": "Scenic cascade reachable by a beautiful short pine forest trek from Vashisht village.",
        "category": "Nature",
        "entry_fee": 0,
        "image": "https://images.unsplash.com/photo-1544644181-1484b3fdfc62?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "2 Hours"
    },
    # Goa
    {
        "destination_id": "665000000000000000000002",
        "name": "Calangute & Baga Beach",
        "description": "Famous energetic beaches with watersports, shacks, parasailing, and vibrant energy.",
        "category": "Beach",
        "entry_fee": 0,
        "image": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "3-4 Hours"
    },
    {
        "destination_id": "665000000000000000000002",
        "name": "Fort Aguada",
        "description": "17th-century Portuguese fortress and lighthouse overlooking the Arabian Sea.",
        "category": "Historical",
        "entry_fee": 50,
        "image": "https://images.unsplash.com/photo-1587974928442-77dc3e0dba72?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "2 Hours"
    },
    {
        "destination_id": "665000000000000000000002",
        "name": "Dudhsagar Falls",
        "description": "Spectacular four-tiered waterfall on Mandovi river nestled inside Bhagwan Mahaveer Sanctuary.",
        "category": "Nature",
        "entry_fee": 500,
        "image": "https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "Half Day"
    },
    # Jaipur
    {
        "destination_id": "665000000000000000000003",
        "name": "Amer Fort (Amber Palace)",
        "description": "Grand hillside fortress blending Rajput and Mughal architecture with Sheesh Mahal (Mirror Palace).",
        "category": "Historical",
        "entry_fee": 200,
        "image": "https://images.unsplash.com/photo-1599661046289-e31897846e41?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "3 Hours"
    },
    {
        "destination_id": "665000000000000000000003",
        "name": "Hawa Mahal (Palace of Winds)",
        "description": "Iconic five-story pink sandstone palace with 953 intricately carved jharokhas.",
        "category": "Historical",
        "entry_fee": 50,
        "image": "https://images.unsplash.com/photo-1609946850426-3d6ec7c81d33?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "1-2 Hours"
    },
    {
        "destination_id": "665000000000000000000003",
        "name": "City Palace & Museum",
        "description": "Regal complex of courtyards, gardens, and royal artifacts in the heart of Jaipur.",
        "category": "Historical",
        "entry_fee": 300,
        "image": "https://images.unsplash.com/photo-1600100397608-f1c50409a27c?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "2-3 Hours"
    },
    # Varanasi
    {
        "destination_id": "665000000000000000000004",
        "name": "Dashashwamedh Ghat",
        "description": "The main and most vibrant Ghat on the river Ganges, famous for grand evening Ganga Aarti.",
        "category": "Religious",
        "entry_fee": 0,
        "image": "https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "2 Hours"
    },
    {
        "destination_id": "665000000000000000000004",
        "name": "Kashi Vishwanath Corridor",
        "description": "One of the 12 sacred Jyotirlingas of Lord Shiva with a beautifully restored golden corridor.",
        "category": "Religious",
        "entry_fee": 0,
        "image": "https://images.unsplash.com/photo-1627894483216-2138af692e32?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "2 Hours"
    },
    {
        "destination_id": "665000000000000000000004",
        "name": "Sarnath Deer Park & Stupa",
        "description": "Historic holy site where Lord Buddha delivered his first sermon after enlightenment.",
        "category": "Historical",
        "entry_fee": 50,
        "image": "https://images.unsplash.com/photo-1590076215667-875d4ef2d7ee?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "3 Hours"
    },
    # Darjeeling
    {
        "destination_id": "665000000000000000000005",
        "name": "Tiger Hill",
        "description": "Famous viewpoint to catch breathtaking sunrise illuminating Mt. Kanchenjunga.",
        "category": "Nature",
        "entry_fee": 50,
        "image": "https://images.unsplash.com/photo-1544644181-1484b3fdfc62?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "2 Hours (Early Morning)"
    },
    {
        "destination_id": "665000000000000000000005",
        "name": "Happy Valley Tea Estate",
        "description": "Historic organic tea plantation established in 1854 offering guided tea processing tours.",
        "category": "Nature",
        "entry_fee": 100,
        "image": "https://images.unsplash.com/photo-1576092768241-dec231879fc3?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "2 Hours"
    },
    {
        "destination_id": "665000000000000000000005",
        "name": "Batasia Loop & War Memorial",
        "description": "Spiral railway loop offering 360-degree panoramic mountain views and landscaped gardens.",
        "category": "Historical",
        "entry_fee": 30,
        "image": "https://images.unsplash.com/photo-1588668214407-6ea9a6d8c272?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "1-2 Hours"
    },
    # Rishikesh
    {
        "destination_id": "665000000000000000000006",
        "name": "Shivpuri Rafting Point",
        "description": "Thrilling 16km white water rafting stretch covering major rapids like Roller Coaster and Golf Course.",
        "category": "Adventure",
        "entry_fee": 800,
        "image": "https://images.unsplash.com/photo-1605649487212-47bdab064df8?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "3 Hours"
    },
    {
        "destination_id": "665000000000000000000006",
        "name": "Ram Jhula & Laxman Jhula",
        "description": "Iconic suspension bridges across the holy Ganges connecting temples, ashrams, and markets.",
        "category": "Historical",
        "entry_fee": 0,
        "image": "https://images.unsplash.com/photo-1582510003544-4d00b7f74220?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "2 Hours"
    },
    {
        "destination_id": "665000000000000000000006",
        "name": "Beatles Ashram (Chaurasi Kutia)",
        "description": "Historic Maharishi Mahesh Yogi ashram where the Beatles composed the White Album in 1968.",
        "category": "Historical",
        "entry_fee": 150,
        "image": "https://images.unsplash.com/photo-1545235617-9465d2a55698?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "2 Hours"
    },
    # Kerala / Munnar
    {
        "destination_id": "665000000000000000000007",
        "name": "Eravikulam National Park",
        "description": "Sanctuary for the endangered Nilgiri Tahr and home to Anamudi, South India's highest peak.",
        "category": "Wildlife",
        "entry_fee": 200,
        "image": "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "3 Hours"
    },
    {
        "destination_id": "665000000000000000000007",
        "name": "Alleppey Backwaters Houseboat",
        "description": "Tranquil cruise through emerald canals, paddy fields, and lagoons on traditional wooden houseboats.",
        "category": "Nature",
        "entry_fee": 2500,
        "image": "https://images.unsplash.com/photo-1593693397690-362cb9666fc2?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "Full Day / Overnight"
    },
    {
        "destination_id": "665000000000000000000007",
        "name": "Mattupetty Dam & Lake",
        "description": "Picturesque storage reservoir offering speed boating, horse riding, and lush green hills.",
        "category": "Family",
        "entry_fee": 50,
        "image": "https://images.unsplash.com/photo-1586348943529-beaae6c28db9?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "2 Hours"
    },
    # Agra
    {
        "destination_id": "665000000000000000000008",
        "name": "Taj Mahal",
        "description": "UNESCO World Heritage ivory-white marble mausoleum on the south bank of the Yamuna river.",
        "category": "Historical",
        "entry_fee": 250,
        "image": "https://images.unsplash.com/photo-1564507592333-c60657eea523?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "3 Hours"
    },
    {
        "destination_id": "665000000000000000000008",
        "name": "Agra Fort",
        "description": "Magnificent red sandstone fortress and former main residence of the Mughal emperors.",
        "category": "Historical",
        "entry_fee": 50,
        "image": "https://images.unsplash.com/photo-1587974928442-77dc3e0dba72?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "2 Hours"
    },
    {
        "destination_id": "665000000000000000000008",
        "name": "Mehtab Bagh",
        "description": "Charbagh garden complex on the opposite riverbank providing stunning sunset views of Taj Mahal.",
        "category": "Nature",
        "entry_fee": 25,
        "image": "https://images.unsplash.com/photo-1600100397608-f1c50409a27c?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "1-2 Hours"
    },
    # Udaipur
    {
        "destination_id": "665000000000000000000009",
        "name": "City Palace Udaipur",
        "description": "Towering lakeside palace complex built over 400 years showcasing Rajasthani and Mughal styles.",
        "category": "Historical",
        "entry_fee": 300,
        "image": "https://images.unsplash.com/photo-1615836245337-f5b9b2303f10?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "3 Hours"
    },
    {
        "destination_id": "665000000000000000000009",
        "name": "Lake Pichola Boat Cruise",
        "description": "Enchanting boat ride passing Lake Palace, Jag Mandir, and historic bathing ghats.",
        "category": "Nature",
        "entry_fee": 450,
        "image": "https://images.unsplash.com/photo-1599661046289-e31897846e41?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "1.5 Hours"
    },
    {
        "destination_id": "665000000000000000000009",
        "name": "Sajjangarh (Monsoon Palace)",
        "description": "Hilltop palace offering breathtaking panoramic views of the city, lakes, and sunset.",
        "category": "Photography",
        "entry_fee": 100,
        "image": "https://images.unsplash.com/photo-1600100397608-f1c50409a27c?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "2 Hours"
    },
    # Andaman
    {
        "destination_id": "665000000000000000000010",
        "name": "Radhanagar Beach (Havelock)",
        "description": "Voted Asia's best beach with powdery white sands, turquoise waters, and lush palm backdrop.",
        "category": "Beach",
        "entry_fee": 0,
        "image": "https://images.unsplash.com/photo-1589136777351-fdc9c9cab193?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "3-4 Hours"
    },
    {
        "destination_id": "665000000000000000000010",
        "name": "Cellular Jail National Memorial",
        "description": "Historic colonial prison known as Kaala Paani commemorating India's freedom struggle.",
        "category": "Historical",
        "entry_fee": 50,
        "image": "https://images.unsplash.com/photo-1590076215667-875d4ef2d7ee?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "2-3 Hours"
    },
    {
        "destination_id": "665000000000000000000010",
        "name": "Elephant Beach Coral Reef",
        "description": "Pristine beach famous for vibrant marine life, coral snorkeling, and sea walking.",
        "category": "Adventure",
        "entry_fee": 1000,
        "image": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=600&q=80",
        "recommended_time": "3 Hours"
    }
]


HOTELS_DATA = [
    # Manali
    {
        "destination_id": "665000000000000000000001",
        "name": "Himalayan Pine Resort & Spa",
        "location": "Old Manali, Manali",
        "price": 2800,
        "rating": 4.5,
        "hotel_type": "Standard",
        "facilities": ["WiFi", "Free Breakfast", "Mountain View", "Bonfire", "Parking"],
        "image": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000001",
        "name": "Snow Peak Backpacker Hostel",
        "location": "Vashisht, Manali",
        "price": 750,
        "rating": 4.3,
        "hotel_type": "Hostel",
        "facilities": ["WiFi", "Cafe", "Shared Lounge", "Lockers", "Trek Guide"],
        "image": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000001",
        "name": "Solang Luxury Mountain Chalet",
        "location": "Solang Valley, Manali",
        "price": 6500,
        "rating": 4.8,
        "hotel_type": "Luxury",
        "facilities": ["Heated Rooms", "Spa", "Fine Dining", "Balcony Jacuzzi", "Ski Rental"],
        "image": "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=600&q=80"
    },
    # Goa
    {
        "destination_id": "665000000000000000000002",
        "name": "Baga Sea Pearl Resort",
        "location": "Baga Beach, North Goa",
        "price": 3200,
        "rating": 4.4,
        "hotel_type": "Resort",
        "facilities": ["Swimming Pool", "Beach Access", "Bar", "Free Breakfast", "WiFi"],
        "image": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000002",
        "name": "Zostel Goa Backpacker Hub",
        "location": "Calangute, Goa",
        "price": 850,
        "rating": 4.6,
        "hotel_type": "Hostel",
        "facilities": ["WiFi", "AC", "Community Kitchen", "Bicycle Rental", "Games Area"],
        "image": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000002",
        "name": "The Heritage Portuguese Villa",
        "location": "Fontainhas, Panaji",
        "price": 4800,
        "rating": 4.7,
        "hotel_type": "Homestay",
        "facilities": ["Heritage Architecture", "Breakfast", "Garden", "WiFi", "Boutique Rooms"],
        "image": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80"
    },
    # Jaipur
    {
        "destination_id": "665000000000000000000003",
        "name": "Haveli Heritage Palace",
        "location": "Bani Park, Jaipur",
        "price": 2600,
        "rating": 4.5,
        "hotel_type": "Standard",
        "facilities": ["Courtyard Dining", "WiFi", "AC", "Rooftop View", "Travel Desk"],
        "image": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000003",
        "name": "Pink City Royal Resort",
        "location": "Amer Road, Jaipur",
        "price": 5400,
        "rating": 4.8,
        "hotel_type": "Luxury",
        "facilities": ["Swimming Pool", "Folk Dance Shows", "Spa", "Multi-Cuisine", "Parking"],
        "image": "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=600&q=80"
    },
    # Varanasi
    {
        "destination_id": "665000000000000000000004",
        "name": "Ganga View Heritage Stay",
        "location": "Assi Ghat, Varanasi",
        "price": 1800,
        "rating": 4.4,
        "hotel_type": "Homestay",
        "facilities": ["River View Balcony", "WiFi", "Rooftop Yoga", "Vegetarian Kitchen"],
        "image": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000004",
        "name": "Kashi Pilgrims Inn",
        "location": "Near Vishwanath Temple, Varanasi",
        "price": 950,
        "rating": 4.2,
        "hotel_type": "Budget",
        "facilities": ["AC", "WiFi", "Hot Water", "24/7 Front Desk"],
        "image": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=600&q=80"
    },
    # Darjeeling
    {
        "destination_id": "665000000000000000000005",
        "name": "Cedar Alpine Tea Resort",
        "location": "Mall Road, Darjeeling",
        "price": 3100,
        "rating": 4.6,
        "hotel_type": "Standard",
        "facilities": ["Kanchenjunga View", "Tea Lounge", "Heater", "WiFi", "Breakfast"],
        "image": "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000005",
        "name": "Himalayan Youth Lodge",
        "location": "Gandhi Road, Darjeeling",
        "price": 800,
        "rating": 4.3,
        "hotel_type": "Budget",
        "facilities": ["WiFi", "Hot Water", "Cozy Beds", "Mountain Guide Desk"],
        "image": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=600&q=80"
    },
    # Rishikesh
    {
        "destination_id": "665000000000000000000006",
        "name": "Riverside Adventure & Yoga Camp",
        "location": "Shivpuri, Rishikesh",
        "price": 1600,
        "rating": 4.7,
        "hotel_type": "Resort",
        "facilities": ["Swiss Tents", "Bonfire", "All Meals Included", "Rafting Booking", "Volleyball"],
        "image": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000006",
        "name": "Holy Ganga Bliss Hotel",
        "location": "Tapovan, Rishikesh",
        "price": 2400,
        "rating": 4.5,
        "hotel_type": "Standard",
        "facilities": ["Ganga View", "Yoga Hall", "Organic Cafe", "WiFi", "AC"],
        "image": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80"
    },
    # Kerala / Munnar
    {
        "destination_id": "665000000000000000000007",
        "name": "Misty Green Tea Valley Resort",
        "location": "Munnar Hills, Kerala",
        "price": 3800,
        "rating": 4.8,
        "hotel_type": "Resort",
        "facilities": ["Tea Estate View", "Ayurvedic Spa", "Infinity Pool", "Restaurant", "Campfire"],
        "image": "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000007",
        "name": "Alleppey Royal Houseboat Stay",
        "location": "Punnamada Lake, Alleppey",
        "price": 7500,
        "rating": 4.9,
        "hotel_type": "Luxury",
        "facilities": ["Private Chef", "AC Bedrooms", "Backwater Cruise", "Fishing", "All Meals"],
        "image": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=600&q=80"
    },
    # Agra
    {
        "destination_id": "665000000000000000000008",
        "name": "Taj Gateway Boutique Hotel",
        "location": "Fatehabad Road, Agra",
        "price": 2200,
        "rating": 4.3,
        "hotel_type": "Standard",
        "facilities": ["Taj View Terrace", "AC", "WiFi", "Restaurant", "Free Parking"],
        "image": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000008",
        "name": "Agra Heritage Homestay",
        "location": "Taj East Gate, Agra",
        "price": 1100,
        "rating": 4.5,
        "hotel_type": "Homestay",
        "facilities": ["Walk to Taj Mahal", "Home Cooked Meals", "WiFi", "Garden"],
        "image": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=600&q=80"
    },
    # Udaipur
    {
        "destination_id": "665000000000000000000009",
        "name": "Lake Pichola Grand Haveli",
        "location": "Lal Ghat, Udaipur",
        "price": 3600,
        "rating": 4.7,
        "hotel_type": "Standard",
        "facilities": ["Rooftop Lake View Dining", "WiFi", "Heritage Decor", "Boat Tour Assistance"],
        "image": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000009",
        "name": "Mewar Royal Palace Hotel",
        "location": "Lake Swaroop Sagar, Udaipur",
        "price": 7200,
        "rating": 4.9,
        "hotel_type": "Luxury",
        "facilities": ["Swimming Pool", "Spa", "Royal Suites", "Fine Dining", "Valet Parking"],
        "image": "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=600&q=80"
    },
    # Andaman
    {
        "destination_id": "665000000000000000000010",
        "name": "Havelock Turquoise Sands Resort",
        "location": "Beach No. 5, Havelock Island",
        "price": 5500,
        "rating": 4.8,
        "hotel_type": "Resort",
        "facilities": ["Private Beach", "Scuba Center", "Seafood Grill", "WiFi", "Spa"],
        "image": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000010",
        "name": "Port Blair Bay View Hotel",
        "location": "Marine Hill, Port Blair",
        "price": 2800,
        "rating": 4.4,
        "hotel_type": "Standard",
        "facilities": ["Harbour View", "AC", "Multi-Cuisine", "Airport Transfer", "WiFi"],
        "image": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=600&q=80"
    }
]


RESTAURANTS_DATA = [
    # Manali
    {
        "destination_id": "665000000000000000000001",
        "name": "Cafe 1947",
        "location": "Old Manali River Bridge",
        "cuisine": "Local Cuisine",
        "price_range": "₹₹",
        "rating": 4.6,
        "popular_dishes": ["Trout Fish Special", "Wood-fired Pizza", "Nutella Crepes", "Ginger Lemon Tea"],
        "image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000001",
        "name": "Chopsticks Himalayan Diner",
        "location": "Mall Road, Manali",
        "cuisine": "Chinese",
        "price_range": "₹₹",
        "rating": 4.5,
        "popular_dishes": ["Tibetan Thukpa", "Steam Momos", "Gyathuk", "Chilli Garlic Noodles"],
        "image": "https://images.unsplash.com/photo-1552611052-33e04de081de?auto=format&fit=crop&w=600&q=80"
    },
    # Goa
    {
        "destination_id": "665000000000000000000002",
        "name": "Britto's Beach Shack & Diner",
        "location": "Baga Beach, Goa",
        "cuisine": "Local Cuisine",
        "price_range": "₹₹",
        "rating": 4.7,
        "popular_dishes": ["Goan Prawn Curry Rice", "Butter Garlic Crab", "Bebinca with Ice Cream"],
        "image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000002",
        "name": "Fisherman's Wharf",
        "location": "Panaji, Goa",
        "cuisine": "Indian",
        "price_range": "₹₹₹",
        "rating": 4.8,
        "popular_dishes": ["Fish Thali", "Stuffed Squid", "Kingfish Rava Fry", "Kokum Cooler"],
        "image": "https://images.unsplash.com/photo-1552611052-33e04de081de?auto=format&fit=crop&w=600&q=80"
    },
    # Jaipur
    {
        "destination_id": "665000000000000000000003",
        "name": "LMB (Laxmi Misthan Bhandar)",
        "location": "Johari Bazaar, Jaipur",
        "cuisine": "Vegetarian",
        "price_range": "₹₹",
        "rating": 4.6,
        "popular_dishes": ["Royal Rajasthani Thali", "Pyaaz Kachori", "Paneer Ghevar", "Dal Baati"],
        "image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000003",
        "name": "Rawat Misthan Sweet & Street Food",
        "location": "Station Road, Jaipur",
        "cuisine": "Street Food",
        "price_range": "₹",
        "rating": 4.7,
        "popular_dishes": ["Famous Pyaaz Kachori", "Mawa Kachori", "Mirchi Vada", "Lassi"],
        "image": "https://images.unsplash.com/photo-1552611052-33e04de081de?auto=format&fit=crop&w=600&q=80"
    },
    # Varanasi
    {
        "destination_id": "665000000000000000000004",
        "name": "Keshari Ruchikar Thali",
        "location": "Dashashwamedh Road, Varanasi",
        "cuisine": "North Indian",
        "price_range": "₹₹",
        "rating": 4.5,
        "popular_dishes": ["Banarasi Thali", "Kadhai Paneer", "Malai Kofta", "Gulab Jamun"],
        "image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000004",
        "name": "Blue Lassi & Tamatar Chaat Corner",
        "location": "Manikarnika Chowk, Varanasi",
        "cuisine": "Street Food",
        "price_range": "₹",
        "rating": 4.8,
        "popular_dishes": ["Pomegranate Coconut Lassi", "Kashi Tamatar Chaat", "Dahi Chutney Golgappe"],
        "image": "https://images.unsplash.com/photo-1552611052-33e04de081de?auto=format&fit=crop&w=600&q=80"
    },
    # Darjeeling
    {
        "destination_id": "665000000000000000000005",
        "name": "Glenary's Bakery & Restaurant",
        "location": "Nehru Road, Darjeeling",
        "cuisine": "North Indian",
        "price_range": "₹₹",
        "rating": 4.8,
        "popular_dishes": ["Darjeeling First Flush Tea", "Apple Pie", "Grilled Chicken Sizzler", "Fresh Croissants"],
        "image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000005",
        "name": "Kunga Tibetan Restaurant",
        "location": "Gandhi Road, Darjeeling",
        "cuisine": "Chinese",
        "price_range": "₹",
        "rating": 4.7,
        "popular_dishes": ["Pork & Veg Momos", "Hot Thukpa", "Wonton Soup", "Tingmo Bread"],
        "image": "https://images.unsplash.com/photo-1552611052-33e04de081de?auto=format&fit=crop&w=600&q=80"
    },
    # Rishikesh
    {
        "destination_id": "665000000000000000000006",
        "name": "Little Buddha Cafe",
        "location": "Lakshman Jhula, Rishikesh",
        "cuisine": "Local Cuisine",
        "price_range": "₹₹",
        "rating": 4.7,
        "popular_dishes": ["Falafel Platter", "Nutella Pancake", "Smoothie Bowls", "Masala Chai"],
        "image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000006",
        "name": "Chotiwala Heritage Restaurant",
        "location": "Swarg Ashram, Rishikesh",
        "cuisine": "North Indian",
        "price_range": "₹₹",
        "rating": 4.4,
        "popular_dishes": ["Special Royal Thali", "Chole Bhature", "Kheer", "Matar Paneer"],
        "image": "https://images.unsplash.com/photo-1552611052-33e04de081de?auto=format&fit=crop&w=600&q=80"
    },
    # Kerala
    {
        "destination_id": "665000000000000000000007",
        "name": "Saravana Bhavan Kerala Cuisine",
        "location": "Munnar Town, Kerala",
        "cuisine": "South Indian",
        "price_range": "₹",
        "rating": 4.6,
        "popular_dishes": ["Ghee Roast Dosa", "Kerala Sadya", "Filter Coffee", "Appam with Veg Stew"],
        "image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000007",
        "name": "Karavalli Spice Backwater Diner",
        "location": "Alleppey Backwaters, Kerala",
        "cuisine": "Local Cuisine",
        "price_range": "₹₹",
        "rating": 4.8,
        "popular_dishes": ["Karimeen Fry", "Prawn Roast", "Duck Mappas", "Malabar Parotta"],
        "image": "https://images.unsplash.com/photo-1552611052-33e04de081de?auto=format&fit=crop&w=600&q=80"
    },
    # Agra
    {
        "destination_id": "665000000000000000000008",
        "name": "Pinch of Spice Mughal Kitchen",
        "location": "Fatehabad Road, Agra",
        "cuisine": "North Indian",
        "price_range": "₹₹₹",
        "rating": 4.7,
        "popular_dishes": ["Murgh Boti Masala", "Dal Makhani", "Paneer Lababdar", "Garlic Naan"],
        "image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000008",
        "name": "Panchi Petha Store & Sweet Corner",
        "location": "Hari Parwat, Agra",
        "cuisine": "Street Food",
        "price_range": "₹",
        "rating": 4.8,
        "popular_dishes": ["Angoori Petha", "Kesar Petha", "Bedmi Puri Aloo", "Dalmoth"],
        "image": "https://images.unsplash.com/photo-1552611052-33e04de081de?auto=format&fit=crop&w=600&q=80"
    },
    # Udaipur
    {
        "destination_id": "665000000000000000000009",
        "name": "Ambrai Waterfront Restaurant",
        "location": "Amet Haveli, Lake Pichola",
        "cuisine": "North Indian",
        "price_range": "₹₹₹",
        "rating": 4.9,
        "popular_dishes": ["Mewari Lal Maas", "Paneer Tikka", "Gatte Curry", "Sunset Cocktail"],
        "image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000009",
        "name": "Jheel's Ginger Coffee Bar & Bakery",
        "location": "Gangaur Ghat, Udaipur",
        "cuisine": "Vegetarian",
        "price_range": "₹₹",
        "rating": 4.7,
        "popular_dishes": ["Lake View Cold Coffee", "Woodfired Thin Crust Pizza", "Apple Cinnamon Pie"],
        "image": "https://images.unsplash.com/photo-1552611052-33e04de081de?auto=format&fit=crop&w=600&q=80"
    },
    # Andaman
    {
        "destination_id": "665000000000000000000010",
        "name": "Something Different – A Beachside Cafe",
        "location": "Beach No. 2, Havelock Island",
        "cuisine": "Local Cuisine",
        "price_range": "₹₹",
        "rating": 4.7,
        "popular_dishes": ["Crab Masala", "Chilli Garlic Prawns", "Woodfired Pizza", "Fresh Lime Soda"],
        "image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=600&q=80"
    },
    {
        "destination_id": "665000000000000000000010",
        "name": "New Lighthouse Seafood Restaurant",
        "location": "Marina Park, Port Blair",
        "cuisine": "Indian",
        "price_range": "₹₹",
        "rating": 4.5,
        "popular_dishes": ["Grilled Tiger Prawns", "Tandoori Pomfret", "Fish Curry", "Butter Naan"],
        "image": "https://images.unsplash.com/photo-1552611052-33e04de081de?auto=format&fit=crop&w=600&q=80"
    }
]


SAMPLE_REVIEWS = [
    {
        "destination_id": "665000000000000000000001",
        "user_name": "Priya Sharma",
        "rating": 5,
        "comment": "Manali is truly a paradise! Paragliding in Solang Valley was the highlight of our 3-day trip. Budget calculator was spot on!",
        "created_at": "2026-08-15"
    },
    {
        "destination_id": "665000000000000000000001",
        "user_name": "Aman Verma",
        "rating": 4,
        "comment": "Incredible views and cozy cafes in Old Manali. The day-wise itinerary made navigation super easy without getting tired.",
        "created_at": "2026-08-20"
    },
    {
        "destination_id": "665000000000000000000002",
        "user_name": "Rohan Gupta",
        "rating": 5,
        "comment": "Unforgettable sunset cruise and water sports at Baga! TravelMate saved us at least 30% by helping us choose budget stays.",
        "created_at": "2026-08-18"
    },
    {
        "destination_id": "665000000000000000000003",
        "user_name": "Ananya Joshi",
        "rating": 5,
        "comment": "Amer fort and Hawa Mahal are architectural marvels. Authentic Dal Baati at LMB was delicious. 10/10 recommended.",
        "created_at": "2026-08-22"
    },
    {
        "destination_id": "665000000000000000000004",
        "user_name": "Vikram Singh",
        "rating": 5,
        "comment": "The evening Ganga Aarti at Dashashwamedh Ghat gave me goosebumps. An immensely spiritual and uplifting experience.",
        "created_at": "2026-08-24"
    },
    {
        "destination_id": "665000000000000000000006",
        "user_name": "Rahul Kumar",
        "rating": 5,
        "comment": "River rafting in Rishikesh was thrilling! Loved the eco-friendly travel tips and camping recommendations.",
        "created_at": "2026-08-25"
    }
]


def seed_database(force=False):
    """Populates database with initial seed data if empty or forced."""
    db = get_db()

    # 1. Users
    if force or db.users.count_documents({}) == 0:
        db.users.delete_many({})
        users_seed = [
            {
                "_id": ObjectId("665000000000000000000101"),
                "name": "Admin TravelMate",
                "email": "admin@travelmate.com",
                "password": generate_password_hash("admin123"),
                "role": "admin",
                "is_active": True,
                "created_at": datetime(2026, 8, 1).strftime("%Y-%m-%d")
            },
            {
                "_id": ObjectId("665000000000000000000102"),
                "name": "Rahul Kumar",
                "email": "rahul@example.com",
                "password": generate_password_hash("password123"),
                "role": "user",
                "is_active": True,
                "phone": "+91 9876543210",
                "city": "New Delhi",
                "created_at": datetime(2026, 8, 25).strftime("%Y-%m-%d")
            }
        ]
        db.users.insert_many(users_seed)

    # 2. Destinations
    if force or db.destinations.count_documents({}) == 0:
        db.destinations.delete_many({})
        db.destinations.insert_many(DESTINATIONS_DATA)

    # 3. Attractions
    if force or db.attractions.count_documents({}) == 0:
        db.attractions.delete_many({})
        attractions_seed = []
        for att in ATTRACTIONS_DATA:
            doc = dict(att)
            doc["_id"] = ObjectId()
            attractions_seed.append(doc)
        db.attractions.insert_many(attractions_seed)

    # 4. Hotels
    if force or db.hotels.count_documents({}) == 0:
        db.hotels.delete_many({})
        hotels_seed = []
        for h in HOTELS_DATA:
            doc = dict(h)
            doc["_id"] = ObjectId()
            hotels_seed.append(doc)
        db.hotels.insert_many(hotels_seed)

    # 5. Restaurants
    if force or db.restaurants.count_documents({}) == 0:
        db.restaurants.delete_many({})
        restaurants_seed = []
        for r in RESTAURANTS_DATA:
            doc = dict(r)
            doc["_id"] = ObjectId()
            restaurants_seed.append(doc)
        db.restaurants.insert_many(restaurants_seed)

    # 6. Reviews
    if force or db.reviews.count_documents({}) == 0:
        db.reviews.delete_many({})
        reviews_seed = []
        for rev in SAMPLE_REVIEWS:
            doc = dict(rev)
            doc["_id"] = ObjectId()
            doc["user_id"] = "665000000000000000000102"
            reviews_seed.append(doc)
        db.reviews.insert_many(reviews_seed)

    # 7. Sample Trips
    if force or db.trips.count_documents({}) == 0:
        db.trips.delete_many({})
        trips_seed = [
            {
                "_id": ObjectId("665000000000000000000201"),
                "user_id": "665000000000000000000102",
                "destination_id": "665000000000000000000001",
                "destination_name": "Manali Snow & Adventure Tour",
                "start_location": "New Delhi",
                "start_date": "2026-10-15",
                "end_date": "2026-10-18",
                "travelers": 2,
                "budget": 14000,
                "interests": ["Nature", "Adventure"],
                "itinerary": [
                    {
                        "day": 1,
                        "title": "Arrival, Acclimatization & Local Exploration",
                        "morning": "Arrive in Manali, check in to hotel, and stroll through Old Manali cafes.",
                        "afternoon": "Visit the 16th-century wooden Hadimba Temple nestled in cedar forests.",
                        "evening": "Enjoy dinner at Chopsticks Himalayan Diner on Mall Road.",
                        "cost": 1500
                    },
                    {
                        "day": 2,
                        "title": "Solang Valley Adventures & Snow Activities",
                        "morning": "Drive to Solang Valley for paragliding and zorbing.",
                        "afternoon": "Cable car ropeway ride with panoramic snow-capped mountain views.",
                        "evening": "Warm cider and riverside dining at Cafe 1947.",
                        "cost": 3200
                    },
                    {
                        "day": 3,
                        "title": "Jogini Waterfall Trek & Departure",
                        "morning": "Scenic hike to Jogini Waterfalls with valley views.",
                        "afternoon": "Souvenir shopping for Himachali shawls and apples at Tibetan Market.",
                        "evening": "Overnight Volvo bus departure to Delhi.",
                        "cost": 1200
                    }
                ],
                "status": "planned",
                "created_at": "2026-08-25 10:00"
            },
            {
                "_id": ObjectId("665000000000000000000202"),
                "user_id": "665000000000000000000102",
                "destination_id": "665000000000000000000002",
                "destination_name": "Goa Coastal Beach Getaway",
                "start_location": "Mumbai",
                "start_date": "2026-11-20",
                "end_date": "2026-11-23",
                "travelers": 3,
                "budget": 22000,
                "interests": ["Beach", "Food"],
                "itinerary": [
                    {
                        "day": 1,
                        "title": "North Goa Beaches & Sunset Shack Dinner",
                        "morning": "Arrival at Dabolim, check into Baga beach resort.",
                        "afternoon": "Relax at Calangute and Baga beach, water sports.",
                        "evening": "Fresh seafood dinner at Britto's Beach Shack.",
                        "cost": 2800
                    },
                    {
                        "day": 2,
                        "title": "Heritage Forts & Panaji Latin Quarter",
                        "morning": "Explore 17th-century Fort Aguada and lighthouse.",
                        "afternoon": "Walk through colorful Portuguese heritage homes in Fontainhas.",
                        "evening": "Sunset cruise on Mandovi River.",
                        "cost": 2200
                    }
                ],
                "status": "planned",
                "created_at": "2026-08-25 11:30"
            }
        ]
        db.trips.insert_many(trips_seed)

    # 8. Sample Favorites (Wishlist)
    if force or db.favorites.count_documents({}) == 0:
        db.favorites.delete_many({})
        favorites_seed = [
            {
                "_id": ObjectId("665000000000000000000301"),
                "user_id": "665000000000000000000102",
                "item_type": "destination",
                "item_id": "665000000000000000000003",
                "created_at": "2026-08-25"
            },
            {
                "_id": ObjectId("665000000000000000000302"),
                "user_id": "665000000000000000000102",
                "item_type": "destination",
                "item_id": "665000000000000000000007",
                "created_at": "2026-08-25"
            }
        ]
        db.favorites.insert_many(favorites_seed)

    print("[SUCCESS] Database seeding completed successfully with 10+ destinations, hotels, food, and attractions!")
