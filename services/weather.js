/**
 * Live Weather Forecast Service for TravelMate (JavaScript)
 * Integrates with Open-Meteo REST API with robust fallback.
 */

const WEATHER_CODE_MAP = {
  0: "Clear Sky",
  1: "Mainly Clear",
  2: "Partly Cloudy",
  3: "Overcast",
  45: "Foggy",
  48: "Depositing Rime Fog",
  51: "Light Drizzle",
  53: "Moderate Drizzle",
  55: "Dense Drizzle",
  61: "Slight Rain",
  63: "Moderate Rain",
  65: "Heavy Rain",
  71: "Slight Snow Fall",
  73: "Moderate Snow Fall",
  75: "Heavy Snow Fall",
  80: "Slight Rain Showers",
  81: "Moderate Rain Showers",
  82: "Violent Rain Showers",
  95: "Thunderstorm"
};

function getFallbackWeather(cityName = "Destination") {
  return {
    city: cityName,
    temperature: 24,
    condition: "Partly Cloudy",
    humidity: 62,
    wind_speed: 12,
    precipitation: 0,
    forecast: [
      { day: "Today", temp_max: 26, temp_min: 18, condition: "Partly Cloudy" },
      { day: "Tomorrow", temp_max: 27, temp_min: 19, condition: "Sunny" },
      { day: "Day 3", temp_max: 25, temp_min: 17, condition: "Clear Sky" },
      { day: "Day 4", temp_max: 24, temp_min: 18, condition: "Light Breeze" },
      { day: "Day 5", temp_max: 26, temp_min: 19, condition: "Mainly Clear" }
    ],
    packing_tips: [
      "Light cotton clothes for day sightseeing",
      "Comfortable walking shoes & sunscreen",
      "Light jacket or sweater for cool evenings",
      "Reusable water bottle & power bank"
    ]
  };
}

async function getWeather(cityName = "India", lat = 20.5937, lon = 78.9629) {
  try {
    const url = `https://api.open-meteo.com/v1/forecast?latitude=${lat}&longitude=${lon}&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m,precipitation&daily=weather_code,temperature_2m_max,temperature_2m_min&timezone=auto`;
    
    // Using global fetch (Node.js 18+)
    const response = await fetch(url, { signal: AbortSignal.timeout(3500) });
    if (!response.ok) {
      return getFallbackWeather(cityName);
    }

    const data = await response.json();
    const current = data.current || {};
    const daily = data.daily || {};

    const weatherCode = current.weather_code || 0;
    const condition = WEATHER_CODE_MAP[weatherCode] || "Clear Sky";

    const daysList = ["Today", "Tomorrow", "Day 3", "Day 4", "Day 5"];
    const forecast = [];
    const dailyCodes = daily.weather_code || [];
    const maxTemps = daily.temperature_2m_max || [];
    const minTemps = daily.temperature_2m_min || [];

    for (let i = 0; i < Math.min(5, maxTemps.length); i++) {
      forecast.push({
        day: daysList[i] || `Day ${i + 1}`,
        temp_max: Math.round(maxTemps[i] || 25),
        temp_min: Math.round(minTemps[i] || 18),
        condition: WEATHER_CODE_MAP[dailyCodes[i]] || "Pleasant"
      });
    }

    const temp = Math.round(current.temperature_2m || 24);
    const packing = [];
    if (temp < 15) {
      packing.push("Heavy woolens, thermal innerwear, gloves & jacket");
    } else if (temp < 22) {
      packing.push("Light jacket, hoodie or cardigans for evening chill");
    } else {
      packing.push("Breathable cotton clothes, sunglasses & sun cap");
    }
    packing.push("Comfortable walking sneakers or trekking boots");
    packing.push("Reusable insulated water bottle & sunscreen");
    packing.push("Universal adapter & portable power bank");

    return {
      city: cityName,
      temperature: temp,
      condition: condition,
      humidity: Math.round(current.relative_humidity_2m || 60),
      wind_speed: Math.round(current.wind_speed_10m || 10),
      precipitation: current.precipitation || 0,
      forecast: forecast.length > 0 ? forecast : getFallbackWeather(cityName).forecast,
      packing_tips: packing
    };
  } catch (err) {
    return getFallbackWeather(cityName);
  }
}

module.exports = {
  getWeather
};
