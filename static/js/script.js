/**
 * TravelMate – Core JavaScript Logic
 * Includes dynamic budget calculator, wishlist AJAX toggle,
 * demo credentials filler, and itinerary interactivity.
 */

document.addEventListener("DOMContentLoaded", function () {
    // 1. Wishlist AJAX Toggle
    const wishlistButtons = document.querySelectorAll(".btn-wishlist-toggle");
    wishlistButtons.forEach((btn) => {
        btn.addEventListener("click", function (e) {
            e.preventDefault();
            e.stopPropagation();

            const itemId = this.getAttribute("data-item-id");
            const itemType = this.getAttribute("data-item-type") || "destination";

            fetch("/wishlist/toggle", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ item_id: itemId, item_type: itemType }),
            })
                .then((res) => res.json())
                .then((data) => {
                    if (data.require_login) {
                        window.location.href = "/login?next=" + encodeURIComponent(window.location.pathname);
                        return;
                    }
                    if (data.success) {
                        const icon = this.querySelector("i");
                        if (data.is_favorite) {
                            this.classList.add("active");
                            if (icon) {
                                icon.classList.remove("bi-heart");
                                icon.classList.add("bi-heart-fill", "text-danger");
                            }
                        } else {
                            this.classList.remove("active");
                            if (icon) {
                                icon.classList.remove("bi-heart-fill", "text-danger");
                                icon.classList.add("bi-heart");
                            }
                        }
                        showToast(data.message);
                    }
                })
                .catch((err) => {
                    console.error("Wishlist error:", err);
                });
        });
    });

    // 2. Dynamic Real-time Budget Calculator
    const budgetInputs = document.querySelectorAll(".calc-input");
    if (budgetInputs.length > 0) {
        function recalculateBudget() {
            const transport = parseFloat(document.getElementById("calc_transport")?.value || 0);
            const hotel = parseFloat(document.getElementById("calc_hotel")?.value || 0);
            const food = parseFloat(document.getElementById("calc_food")?.value || 0);
            const activities = parseFloat(document.getElementById("calc_activities")?.value || 0);
            const shopping = parseFloat(document.getElementById("calc_shopping")?.value || 0);
            const other = parseFloat(document.getElementById("calc_other")?.value || 0);
            const travelers = Math.max(1, parseInt(document.getElementById("calc_travelers")?.value || 1));

            const total = transport + hotel + food + activities + shopping + other;
            const perPerson = Math.round(total / travelers);

            const totalEl = document.getElementById("display_total_cost");
            const perPersonEl = document.getElementById("display_per_person");

            if (totalEl) totalEl.textContent = "₹" + total.toLocaleString("en-IN");
            if (perPersonEl) perPersonEl.textContent = "₹" + perPerson.toLocaleString("en-IN");

            // Update Breakdown percentages
            if (total > 0) {
                updateProgress("bar_transport", (transport / total) * 100);
                updateProgress("bar_hotel", (hotel / total) * 100);
                updateProgress("bar_food", (food / total) * 100);
                updateProgress("bar_activities", (activities / total) * 100);
                updateProgress("bar_shopping", (shopping / total) * 100);
                updateProgress("bar_other", (other / total) * 100);
            }
        }

        function updateProgress(id, pct) {
            const el = document.getElementById(id);
            if (el) {
                el.style.width = Math.max(2, Math.round(pct)) + "%";
                el.setAttribute("aria-valuenow", Math.round(pct));
            }
        }

        budgetInputs.forEach((inp) => {
            inp.addEventListener("input", recalculateBudget);
        });
        recalculateBudget();
    }

    // 3. Demo Credentials Auto-Fill
    const fillUserBtn = document.getElementById("btn-fill-user-demo");
    const fillAdminBtn = document.getElementById("btn-fill-admin-demo");
    const emailInput = document.getElementById("login_email");
    const passwordInput = document.getElementById("login_password");

    if (fillUserBtn && emailInput && passwordInput) {
        fillUserBtn.addEventListener("click", function () {
            emailInput.value = "rahul@example.com";
            passwordInput.value = "password123";
        });
    }

    if (fillAdminBtn && emailInput && passwordInput) {
        fillAdminBtn.addEventListener("click", function () {
            emailInput.value = "admin@travelmate.com";
            passwordInput.value = "admin123";
        });
    }

    // 4. Star Rating Widget for Reviews
    const starRadios = document.querySelectorAll(".star-rating-input input");
    const starLabels = document.querySelectorAll(".star-rating-input label");
    starLabels.forEach((label, idx) => {
        label.addEventListener("mouseenter", function () {
            starLabels.forEach((l, i) => {
                const icon = l.querySelector("i");
                if (icon) {
                    if (i <= idx) {
                        icon.classList.remove("bi-star");
                        icon.classList.add("bi-star-fill", "text-warning");
                    } else {
                        icon.classList.remove("bi-star-fill", "text-warning");
                        icon.classList.add("bi-star");
                    }
                }
            });
        });
    });
});

// Toast notification helper
function showToast(message) {
    let container = document.getElementById("toast-notification-container");
    if (!container) {
        container = document.createElement("div");
        container.id = "toast-notification-container";
        container.className = "position-fixed bottom-0 end-0 p-3";
        container.style.zIndex = "9999";
        document.body.appendChild(container);
    }

    const toastEl = document.createElement("div");
    toastEl.className = "toast align-items-center text-bg-dark border-0 shadow-lg show";
    toastEl.setAttribute("role", "alert");
    toastEl.setAttribute("aria-live", "assertive");
    toastEl.setAttribute("aria-atomic", "true");
    toastEl.innerHTML = `
        <div class="d-flex">
            <div class="toast-body d-flex align-items-center gap-2">
                <i class="bi bi-info-circle-fill text-primary"></i>
                <span>${message}</span>
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
        </div>
    `;
    container.appendChild(toastEl);

    setTimeout(() => {
        toastEl.classList.remove("show");
        setTimeout(() => toastEl.remove(), 300);
    }, 3000);
}
