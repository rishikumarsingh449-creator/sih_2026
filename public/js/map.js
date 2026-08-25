/**
 * TravelMate – Leaflet.js Interactive Map Integration
 * Supports multi-category filters, custom icon pins, and rich popups.
 */

let mapInstance = null;
let allMarkersGroup = null;
let markersData = [];

function initTravelMateMap(containerId = "leaflet-map-container", defaultLat = 22.5, defaultLng = 79.5, defaultZoom = 5) {
    const container = document.getElementById(containerId);
    if (!container) return;

    // Destroy existing instance if any
    if (mapInstance) {
        mapInstance.remove();
    }

    // Initialize Leaflet Map
    mapInstance = L.map(containerId).setView([defaultLat, defaultLng], defaultZoom);

    // OpenStreetMap Tile Layer
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        maxZoom: 18,
    }).addTo(mapInstance);

    allMarkersGroup = L.layerGroup().addTo(mapInstance);

    // Fetch markers from server
    fetch("/api/map-data")
        .then((res) => res.json())
        .then((data) => {
            markersData = data.markers || [];
            renderMarkers("all");
        })
        .catch((err) => {
            console.error("Map data fetch error:", err);
        });

    // Layer filter buttons
    const filterBtns = document.querySelectorAll(".map-filter-btn");
    filterBtns.forEach((btn) => {
        btn.addEventListener("click", function () {
            filterBtns.forEach((b) => b.classList.remove("active", "btn-primary", "btn-dark"));
            filterBtns.forEach((b) => b.classList.add("btn-outline-secondary"));

            this.classList.remove("btn-outline-secondary");
            this.classList.add("active", "btn-primary");

            const filterType = this.getAttribute("data-filter") || "all";
            renderMarkers(filterType);
        });
    });
}

function getCustomIcon(type) {
    let iconClass = "bi-geo-alt-fill";
    let bgClass = "bg-primary";

    if (type === "destination") {
        iconClass = "bi-compass-fill";
        bgClass = "bg-primary";
    } else if (type === "attraction") {
        iconClass = "bi-camera-fill";
        bgClass = "bg-warning";
    } else if (type === "hotel") {
        iconClass = "bi-building-fill";
        bgClass = "bg-success";
    } else if (type === "restaurant") {
        iconClass = "bi-egg-fried";
        bgClass = "bg-danger";
    }

    return L.divIcon({
        className: "custom-leaflet-pin",
        html: `<div class="pin-badge ${bgClass} text-white rounded-circle shadow-sm d-flex align-items-center justify-content-center" style="width: 32px; height: 32px; font-size: 16px; border: 2px solid white;">
                <i class="bi ${iconClass}"></i>
               </div>`,
        iconSize: [32, 32],
        iconAnchor: [16, 32],
        popupAnchor: [0, -32]
    });
}

function renderMarkers(filterType = "all") {
    if (!allMarkersGroup || !mapInstance) return;
    allMarkersGroup.clearLayers();

    const filtered = filterType === "all" ? markersData : markersData.filter((m) => m.type === filterType);

    filtered.forEach((m) => {
        if (m.lat && m.lng) {
            const icon = getCustomIcon(m.type);
            const marker = L.marker([m.lat, m.lng], { icon: icon });

            const popupContent = `
                <div class="map-popup-card p-1" style="max-width: 220px;">
                    ${m.image ? `<img src="${m.image}" alt="${m.name}" style="width: 100%; height: 90px; object-fit: cover; border-radius: 6px; margin-bottom: 6px;">` : ""}
                    <h6 class="fw-bold mb-1 fs-6">${m.name}</h6>
                    <div class="small text-muted mb-1"><i class="bi bi-geo-alt me-1"></i>${m.location}</div>
                    <div class="d-flex justify-content-between align-items-center mb-2">
                        <span class="badge bg-secondary-subtle text-dark">${m.category}</span>
                        ${m.rating ? `<span class="badge bg-warning text-dark"><i class="bi bi-star-fill me-1"></i>${m.rating}</span>` : ""}
                    </div>
                    ${m.url ? `<a href="${m.url}" class="btn btn-sm btn-primary w-100 py-1" style="font-size: 0.8rem;">View Details</a>` : ""}
                </div>
            `;

            marker.bindPopup(popupContent);
            allMarkersGroup.addLayer(marker);
        }
    });
}

document.addEventListener("DOMContentLoaded", function () {
    if (document.getElementById("leaflet-map-container")) {
        initTravelMateMap("leaflet-map-container");
    }
});
