/**
 * Reviews and Rating Management Routes (JavaScript / Express)
 */

const express = require("express");
const router = express.Router();
const { getDb, toObjectId } = require("../config/db");
const { isAuthenticated } = require("./auth");

// POST /review/add
router.post("/review/add", isAuthenticated, async (req, res) => {
  try {
    const db = getDb();
    const userId = req.session.userId;
    const userName = req.session.name || "Traveler";
    const { destination_id, rating, comment } = req.body;

    if (!destination_id || !comment) {
      req.flash("warning", "Please provide a rating and written feedback.");
      return res.redirect(req.get("referer") || "/");
    }

    const ratingVal = Math.max(1, Math.min(Number(rating) || 5, 5));

    const reviewDoc = {
      user_id: userId,
      user_name: userName,
      destination_id: String(destination_id),
      rating: ratingVal,
      comment: comment.trim(),
      created_at: new Date().toISOString().split("T")[0]
    };

    await db.collection("reviews").insertOne(reviewDoc);

    // Recalculate average rating for destination
    const allDestReviews = await db.collection("reviews").find({
      destination_id: { $in: [String(destination_id), toObjectId(destination_id)] }
    }).toArray();

    if (allDestReviews.length > 0) {
      const sum = allDestReviews.reduce((acc, r) => acc + (Number(r.rating) || 5), 0);
      const avgRating = Number((sum / allDestReviews.length).toFixed(1));
      await db.collection("destinations").updateOne(
        { _id: toObjectId(destination_id) },
        { $set: { rating: avgRating } }
      );
    }

    req.flash("success", "Thank you! Your review and rating have been posted.");
    res.redirect(`/destination/${destination_id}`);
  } catch (err) {
    console.error("Add review error:", err);
    req.flash("danger", "Could not submit review.");
    res.redirect(req.get("referer") || "/");
  }
});

// POST /review/:id/delete
router.post("/review/:id/delete", isAuthenticated, async (req, res) => {
  try {
    const db = getDb();
    const userId = req.session.userId;
    const userRole = req.session.role;

    const review = await db.collection("reviews").findOne({ _id: toObjectId(req.params.id) });
    if (!review) {
      req.flash("danger", "Review not found.");
      return res.redirect(req.get("referer") || "/");
    }

    if (String(review.user_id) !== String(userId) && userRole !== "admin") {
      req.flash("danger", "You do not have permission to delete this review.");
      return res.redirect(req.get("referer") || "/");
    }

    const destId = review.destination_id;
    await db.collection("reviews").deleteOne({ _id: toObjectId(req.params.id) });

    // Recalculate average rating
    const allDestReviews = await db.collection("reviews").find({
      destination_id: { $in: [String(destId), toObjectId(destId)] }
    }).toArray();

    let avgRating = 4.5;
    if (allDestReviews.length > 0) {
      const sum = allDestReviews.reduce((acc, r) => acc + (Number(r.rating) || 5), 0);
      avgRating = Number((sum / allDestReviews.length).toFixed(1));
    }
    await db.collection("destinations").updateOne(
      { _id: toObjectId(destId) },
      { $set: { rating: avgRating } }
    );

    req.flash("info", "Review deleted successfully.");
    res.redirect(req.get("referer") || "/");
  } catch (err) {
    res.redirect(req.get("referer") || "/");
  }
});

module.exports = router;
