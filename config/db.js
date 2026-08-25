/**
 * Database Connection Module for TravelMate (JavaScript / Node.js)
 * Native MongoDB Driver connection with retry and Atlas support.
 */

const { MongoClient, ObjectId } = require("mongodb");
const path = require("path");
require("dotenv").config({ path: path.resolve(__dirname, "../.env") });

let _dbInstance = null;
let _clientInstance = null;

/**
 * Safely converts string or ObjectId to BSON ObjectId
 */
function toObjectId(idVal) {
  if (!idVal) return null;
  if (idVal instanceof ObjectId) return idVal;
  try {
    return new ObjectId(String(idVal));
  } catch (err) {
    return idVal;
  }
}

/**
 * Initializes connection to MongoDB Atlas
 */
async function initDb(maxRetries = 3) {
  if (_dbInstance) return _dbInstance;

  const mongoUri = process.env.MONGO_URI || "mongodb://localhost:27017/travelmate_db";
  const isRemote = mongoUri.includes("mongodb+srv://") || mongoUri.includes("mongodb.net");
  const timeoutMs = isRemote ? 12000 : 3000;

  for (let attempt = 1; attempt <= maxRetries; attempt++) {
    try {
      const client = new MongoClient(mongoUri, {
        serverSelectionTimeoutMS: timeoutMs,
        connectTimeoutMS: timeoutMs,
        socketTimeoutMS: 15000,
        retryWrites: true
      });

      await client.connect();
      await client.db("admin").command({ ping: 1 });

      let dbName = "travelmate_db";
      if (mongoUri.includes("/") && !mongoUri.endsWith("/")) {
        const potential = mongoUri.split("/").pop().split("?")[0];
        if (potential) dbName = potential;
      }

      _clientInstance = client;
      _dbInstance = client.db(dbName);

      console.log("\n=======================================================");
      console.log(`[DATABASE SUCCESS] Connected to MongoDB Atlas: ${dbName}`);
      console.log("=======================================================\n");

      return _dbInstance;
    } catch (err) {
      if (attempt < maxRetries && isRemote) {
        console.warn(`[DATABASE RETRY] Connection attempt ${attempt} failed (${err.message}), retrying in 1s...`);
        await new Promise((res) => setTimeout(res, 1000));
      } else {
        console.error(`[DATABASE ERROR] Failed to connect to MongoDB (${err.message})`);
        throw err;
      }
    }
  }

  return _dbInstance;
}

/**
 * Returns the active MongoDB Database instance
 */
function getDb() {
  if (!_dbInstance) {
    throw new Error("Database not initialized. Please call initDb() first.");
  }
  return _dbInstance;
}

module.exports = {
  initDb,
  getDb,
  toObjectId,
  ObjectId
};
