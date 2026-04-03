// =============================================================================
//  MedPrice AI — map.js
//  Dual-mode map: Online e-pharmacies + Physical pharmacy stores
//  Live geolocation · OSRM street routing · Medicine deep-links
// =============================================================================

let map;
let markers       = [];
let userLocation  = { lat: 28.6139, lng: 77.2090 }; // Default: New Delhi
let userMarker    = null;
let activeRouteLayer  = null;
let activeGlowLayer   = null;
let currentQuery  = "";   // kept in sync from script.js so popups have the search term

// ── BUILD PLATFORM DEEP-LINK (mirrors components.js logic) ──────────────────
function buildPharmacySearchUrl(platform, query) {
    const enc = encodeURIComponent(query);
    switch (platform.toLowerCase()) {
        case "1mg":       return `https://www.1mg.com/search/all?name=${enc}`;
        case "pharmeasy": return `https://pharmeasy.in/search/all?name=${enc}`;
        case "netmeds":   return `https://www.netmeds.com/catalogsearch/result/${enc}/all`;
        default:          return "#";
    }
}

// ── MAP INIT ─────────────────────────────────────────────────────────────────
function initMap() {
    map = L.map("map", { zoomControl: false, attributionControl: false })
            .setView([userLocation.lat, userLocation.lng], 13);

    // Dark CRT-style tile layer
    L.tileLayer("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", {
        attribution: "&copy; OpenStreetMap contributors &copy; CARTO",
        subdomains: "abcd",
        maxZoom: 20
    }).addTo(map);

    L.control.zoom({ position: "topright" }).addTo(map);

    updateUserMarker(userLocation.lat, userLocation.lng);

    // ── "📍 Find Me" control ──
    const locateControl = L.control({ position: "topright" });
    locateControl.onAdd = function () {
        const div = L.DomUtil.create("div", "leaflet-bar leaflet-control");
        div.innerHTML = `
            <button
                id="find-me-btn"
                onclick="requestGeolocation()"
                style="
                    background: rgba(6,15,35,0.95);
                    color: #00f5ff;
                    border: 1px solid rgba(0,245,255,0.35);
                    padding: 8px 14px;
                    border-radius: 8px;
                    cursor: pointer;
                    font-family: Outfit, sans-serif;
                    font-weight: 700;
                    font-size: 0.82rem;
                    letter-spacing: 0.4px;
                    box-shadow: 0 0 10px rgba(0,245,255,0.2);
                    transition: box-shadow 0.2s, background 0.2s;
                    white-space: nowrap;
                "
                onmouseover="this.style.boxShadow='0 0 18px rgba(0,245,255,0.5)'; this.style.background='rgba(0,245,255,0.08)'"
                onmouseout="this.style.boxShadow='0 0 10px rgba(0,245,255,0.2)'; this.style.background='rgba(6,15,35,0.95)'"
            >📍 Find Me</button>`;
        return div;
    };
    locateControl.addTo(map);

    requestGeolocation();
}

// ── USER MARKER — glowing cyan pulse ────────────────────────────────────────
function updateUserMarker(lat, lng) {
    if (userMarker) map.removeLayer(userMarker);

    const icon = L.divIcon({
        className: "",
        html: `
            <div style="position:relative; width:20px; height:20px;">
                <!-- outer pulse ring -->
                <div style="
                    position:absolute; inset:-6px;
                    border-radius:50%;
                    background: rgba(56,189,248,0.15);
                    animation: userPulse 2s ease-out infinite;
                "></div>
                <!-- inner dot -->
                <div style="
                    position:absolute; inset:2px;
                    background: #38bdf8;
                    border-radius:50%;
                    border: 2.5px solid #fff;
                    box-shadow: 0 0 12px #38bdf8, 0 0 25px rgba(56,189,248,0.6);
                "></div>
            </div>
            <style>
                @keyframes userPulse {
                    0%   { transform: scale(1);   opacity: 0.8; }
                    100% { transform: scale(2.5); opacity: 0; }
                }
            </style>`,
        iconSize:   [20, 20],
        iconAnchor: [10, 10],
    });

    userMarker = L.marker([lat, lng], { icon, zIndexOffset: 1000 })
        .addTo(map)
        .bindTooltip("📍 You are here", {
            permanent: false,
            direction: "top",
            className: "user-tooltip",
        });
}

// ── GEOLOCATION ──────────────────────────────────────────────────────────────
function requestGeolocation() {
    if (!("geolocation" in navigator)) {
        alert("Geolocation is not supported by this browser.");
        return;
    }
    navigator.geolocation.getCurrentPosition(
        (pos) => {
            userLocation = { lat: pos.coords.latitude, lng: pos.coords.longitude };
            map.flyTo([userLocation.lat, userLocation.lng], 14, { animate: true, duration: 1.5 });
            updateUserMarker(userLocation.lat, userLocation.lng);
        },
        (err) => {
            console.warn("Geolocation failed:", err);
            if (err.code === err.PERMISSION_DENIED) {
                alert("⚠️ Location access denied. Allow location permissions to see your live position on the map.");
            }
        },
        { enableHighAccuracy: true, timeout: 8000 }
    );
}

// ── CLEAR MARKERS ────────────────────────────────────────────────────────────
function clearMarkers() {
    markers.forEach(m => map.removeLayer(m));
    markers = [];
}

// ── CLEAR ROUTE ──────────────────────────────────────────────────────────────
function clearRoute() {
    if (activeRouteLayer) { map.removeLayer(activeRouteLayer); activeRouteLayer = null; }
    if (activeGlowLayer)  { map.removeLayer(activeGlowLayer);  activeGlowLayer  = null; }
}

// ── OSRM STREET-LEVEL ROUTING ────────────────────────────────────────────────
function drawRoute(destLng, destLat, shopName) {
    clearRoute();

    const url =
        `https://router.project-osrm.org/route/v1/driving/` +
        `${userLocation.lng},${userLocation.lat};${destLng},${destLat}` +
        `?geometries=geojson&overview=full`;

    fetch(url)
        .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(data => {
            if (!data.routes?.length) { alert("⚠️ No route found."); return; }

            const route    = data.routes[0].geometry;
            const distKm   = (data.routes[0].distance / 1000).toFixed(1);
            const durMin   = Math.ceil(data.routes[0].duration / 60);

            // Glow layer (wide + translucent)
            activeGlowLayer = L.geoJSON(route, {
                style: { color: "#00f5ff", weight: 14, opacity: 0.12, lineJoin: "round", lineCap: "round" }
            }).addTo(map);

            // Main route line
            activeRouteLayer = L.geoJSON(route, {
                style: { color: "#00f5ff", weight: 4, opacity: 0.9, lineJoin: "round", lineCap: "round" }
            }).addTo(map);

            map.flyToBounds(activeRouteLayer.getBounds(), { padding: [60, 60], duration: 1.5 });

            // Route info popup at destination
            L.popup({ closeButton: true, className: "" })
                .setLatLng([destLat, destLng])
                .setContent(`
                    <div style="
                        font-family:Outfit,sans-serif;
                        color:#e2f4ff;
                        padding:6px 2px;
                        text-align:center;
                        min-width:160px;
                    ">
                        <div style="font-weight:800;font-size:1em;margin-bottom:6px;color:#00f5ff;">
                            🗺️ Route to ${shopName}
                        </div>
                        <div style="font-size:0.88em;color:#4a7f9c;display:flex;justify-content:center;gap:10px;">
                            <span>📏 ${distKm} km</span>
                            <span>⏱ ~${durMin} min</span>
                        </div>
                    </div>`)
                .openOn(map);
        })
        .catch(err => {
            console.error("OSRM error:", err);
            alert("⚠️ Routing failed. Please check your connection.");
        });
}

// ── MAIN MAP UPDATE ───────────────────────────────────────────────────────────
/**
 * Renders all pharmacy pins on the map.
 * @param {Array}  prices  Enriched price objects from the API.
 * @param {string} query   The medicine name (used to build deep-link URLs).
 */
function updateMapMarkers(prices, query) {
    if (!map) return;

    currentQuery = query || "";
    clearMarkers();
    clearRoute();

    if (!prices || prices.length === 0) return;

    const baseLat = userLocation.lat;
    const baseLng = userLocation.lng;
    const bounds  = [[baseLat, baseLng]];

    prices.forEach((p) => {
        // Deterministic scatter based on platform name
        let hash = 0;
        const seed = p.platform || "Unknown";
        for (let i = 0; i < seed.length; i++) {
            hash = Math.imul(31, hash) + seed.charCodeAt(i) | 0;
        }
        const q1 = Math.abs(Math.sin(hash) * 10000) % 1;
        const q2 = Math.abs(Math.cos(hash) * 10000) % 1;

        const scale  = p.is_local === false ? 5.0 : 0.045;
        const platLat = baseLat + (q1 - 0.5) * scale;
        const platLng = baseLng + (q2 - 0.5) * scale;
        bounds.push([platLat, platLng]);

        // Colour by price status
        let color = "#ffcc00";                         // fair → amber
        if (p.status === "Cheap")      color = "#00ff9d"; // green
        if (p.status === "Overpriced") color = "#ff3d6b"; // red

        const isPhysical = p.type === "physical";

        // ── Pin shape: circle = online, diamond = physical ─────────────────
        const size  = p.status === "Cheap" ? 22 : 16;
        const shape = isPhysical
            ? `border-radius:4px; transform:rotate(45deg);`
            : `border-radius:50%;`;

        const icon = L.divIcon({
            className: "",
            html: `
                <div style="
                    width:${size}px; height:${size}px;
                    background:${color};
                    ${shape}
                    border:2px solid rgba(255,255,255,0.7);
                    box-shadow:0 0 10px ${color}, 0 0 20px ${color}55;
                    transition:transform 0.25s;
                "></div>`,
            iconSize:    [size, size],
            iconAnchor:  [size / 2, size / 2],
            popupAnchor: [0, -(size / 2 + 4)],
        });

        // ── Type label ───────────────────────────────────────────────────────
        const typeLabel = isPhysical
            ? `<div style="color:#00ff9d;font-size:0.72rem;font-weight:700;letter-spacing:0.4px;margin-bottom:4px;">🏪 PHYSICAL STORE</div>`
            : `<div style="color:#00f5ff;font-size:0.72rem;font-weight:700;letter-spacing:0.4px;margin-bottom:4px;">🌐 ONLINE PHARMACY</div>`;

        // ── Action button in popup ───────────────────────────────────────────
        let actionBtn = "";

        if (isPhysical) {
            const safeId = `route-${seed.replace(/\s+/g, "-").toLowerCase()}`;
            actionBtn = `
                <button
                    id="${safeId}"
                    data-lat="${platLat}"
                    data-lng="${platLng}"
                    data-shop="${seed}"
                    onclick="
                        const b=document.getElementById('${safeId}');
                        drawRoute(parseFloat(b.dataset.lng), parseFloat(b.dataset.lat), b.dataset.shop);
                    "
                    style="
                        margin-top:10px; width:100%; padding:7px 12px;
                        background:linear-gradient(135deg,#059669,#00ff9d);
                        color:#001a10; border:none; border-radius:8px;
                        font-family:Outfit,sans-serif; font-weight:800;
                        font-size:0.82rem; cursor:pointer; letter-spacing:0.3px;
                        box-shadow:0 0 14px rgba(0,255,157,0.5);
                        transition:box-shadow 0.2s;
                    "
                    onmouseover="this.style.boxShadow='0 0 22px rgba(0,255,157,0.9)'"
                    onmouseout="this.style.boxShadow='0 0 14px rgba(0,255,157,0.5)'"
                >Get Directions 🗺️</button>`;
        } else {
            // Deep-link to medicine search page, not just the homepage
            const deepUrl = buildPharmacySearchUrl(p.platform, currentQuery);
            actionBtn = `
                <a
                    href="${deepUrl}"
                    target="_blank"
                    rel="noopener noreferrer"
                    style="
                        display:block; margin-top:10px; padding:7px 12px;
                        background:linear-gradient(135deg,#0284c7,#00f5ff);
                        color:#00081a; border-radius:8px;
                        font-family:Outfit,sans-serif; font-weight:800;
                        font-size:0.82rem; text-decoration:none; text-align:center;
                        letter-spacing:0.3px;
                        box-shadow:0 0 14px rgba(0,245,255,0.5);
                        transition:box-shadow 0.2s;
                    "
                    onmouseover="this.style.boxShadow='0 0 22px rgba(0,245,255,0.9)'"
                    onmouseout="this.style.boxShadow='0 0 14px rgba(0,245,255,0.5)'"
                >Buy on ${p.platform} 🛒</a>`;
        }

        // ── Popup content ────────────────────────────────────────────────────
        const popup = `
            <div style="
                font-family:Outfit,sans-serif;
                color:#e2f4ff;
                padding:6px 2px;
                text-align:center;
                min-width:165px;
            ">
                <div style="font-weight:800;font-size:1.05em;margin-bottom:2px;color:#e2f4ff;">
                    ${p.platform}
                </div>
                ${typeLabel}
                <div style="
                    font-family:'JetBrains Mono',monospace;
                    font-size:1.5em; font-weight:700;
                    color:#e2f4ff; margin:4px 0 2px;
                ">₹${Number(p.price).toFixed(2)}</div>
                <div style="
                    color:${color}; font-weight:800;
                    text-transform:uppercase; font-size:0.78em;
                    letter-spacing:0.5px;
                ">${p.status}</div>
                ${actionBtn}
            </div>`;

        const marker = L.marker([platLat, platLng], { icon }).addTo(map);
        marker.bindPopup(popup, { maxWidth: 230 });
        marker.bindTooltip(p.platform, {
            permanent: true,
            direction: "bottom",
            className: "platform-tooltip",
            offset: [0, size / 2 + 4],
        });

        markers.push(marker);
    });

    // Fly to fit all pins + user
    if (bounds.length > 1) {
        map.flyToBounds(bounds, { padding: [50, 50], maxZoom: 15, duration: 1.5 });
    }
}

window.initMap = initMap;