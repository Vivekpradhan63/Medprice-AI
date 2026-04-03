/**
 * components.js — MedPrice AI
 * Renders search results with futuristic card UI.
 * Deep-links for online pharmacies are built from the current query.
 */

// Platform icon mapping
const PLATFORM_ICONS = {
    "1mg":              "💊",
    "pharmeasy":        "🟢",
    "netmeds":          "💙",
    "Apollo Pharmacy":  "🏥",
    "MedPlus":          "➕",
};

/**
 * Builds a deep-link URL to the medicine search page on an online pharmacy.
 * @param {string} platform  Platform key from the API
 * @param {string} query     The searched medicine name
 * @returns {string} Full URL
 */
function buildPharmacyUrl(platform, query) {
    const encoded = encodeURIComponent(query);
    switch (platform.toLowerCase()) {
        case "1mg":
            return `https://www.1mg.com/search/all?name=${encoded}`;
        case "pharmeasy":
            return `https://pharmeasy.in/search/all?name=${encoded}`;
        case "netmeds":
            return `https://www.netmeds.com/catalogsearch/result/${encoded}/all`;
        default:
            return "#";
    }
}

/**
 * Main display function — renders all price cards + insight pills.
 * @param {object} data       Full API response object
 * @param {string} query      The medicine name that was searched
 */
function displayResults(data, query = "", append = false) {
    const resultsContainer = document.getElementById("results");
    const emptyState       = document.getElementById("emptyState");

    if (!append) {
        emptyState.classList.add("hidden");
        resultsContainer.innerHTML = "";
    } else {
        emptyState.classList.add("hidden");
    }

    if (!data.prices || data.prices.length === 0) {
        if (!append) emptyState.classList.remove("hidden");
        return;
    }
    
    // Add medicine grouping header
    const header = document.createElement("h4");
    header.style.color = "var(--cyan)";
    header.style.margin = "1.5rem 0 0.5rem 0";
    header.style.textTransform = "capitalize";
    header.style.fontSize = "1.1rem";
    header.textContent = query;
    resultsContainer.appendChild(header);

    // Uses Section Update
    if (data.uses && data.uses !== "Unknown use case.") {
        const usesPill = document.createElement("div");
        usesPill.className = "insight-pill fade-in-up";
        usesPill.style.cssText = "background: rgba(139, 92, 246, 0.1); border-color: rgba(139, 92, 246, 0.3); margin-bottom: 0.5rem;";
        usesPill.innerHTML = `<strong style="color: #c4b5fd;">What it's used for:</strong> <span style="color: #e2e8f0;">${data.uses}</span>`;
        resultsContainer.appendChild(usesPill);
    }
    
    // Best Price pill
    if (data.cheapest_option) {
        const bestPill = document.createElement("div");
        bestPill.className = "insight-pill fade-in-up delay-1";
        bestPill.style.marginBottom = "0.5rem";
        bestPill.innerHTML = `🏆 Best Deal: <strong class="success-text">₹${Number(data.cheapest_option.price).toFixed(2)}</strong> &nbsp;at&nbsp; <strong class="gradient-text">${data.cheapest_option.platform}</strong>`;
        resultsContainer.appendChild(bestPill);
    }

    // Savings insight pill
    if (data.insight && data.insight !== "No savings insight available") {
        const savePill = document.createElement("div");
        savePill.className = "insight-pill fade-in-up delay-1";
        savePill.style.marginBottom = "1rem";
        savePill.innerHTML = `💡 ${data.insight}`;
        resultsContainer.appendChild(savePill);
    }

    // Sort cheapest first
    const sortedPrices = [...data.prices].sort((a, b) => a.price - b.price);

    // Non-local warning banner
    const isAnyNonLocal = data.prices.some(p => p.is_local === false);
    if (isAnyNonLocal) {
        const warning = document.createElement("div");
        warning.innerHTML = `
            <span style="font-size:1.1em;">📡</span>
            <span>Not available locally — showing nearest alternatives.</span>
        `;
        warning.style.cssText = `
            display: flex;
            align-items: center;
            gap: 0.6rem;
            background: rgba(255, 61, 107, 0.08);
            border: 1px solid rgba(255, 61, 107, 0.35);
            color: #ff7eb3;
            padding: 0.75rem 1rem;
            border-radius: 12px;
            margin-bottom: 0.75rem;
            font-weight: 500;
            font-size: 0.87rem;
            font-family: Outfit, sans-serif;
            animation: slideUp 0.4s ease forwards;
        `;
        resultsContainer.appendChild(warning);
    }

    // Build each result card
    sortedPrices.forEach((p, index) => {
        const card = document.createElement("div");
        const statusClass = p.status ? p.status.toLowerCase() : "fair";
        card.className = `result-card ${statusClass}`;
        card.style.animationDelay = `${index * 0.05}s`;

        const icon  = PLATFORM_ICONS[p.platform] || "💊";
        const price = typeof p.price === "number" ? p.price.toFixed(2) : p.price;

        // Build status badge label
        const badgeLabels = { cheap: "Best Price", fair: "Fair", overpriced: "High" };
        const badgeEmoji  = { cheap: "✅", fair: "⚖️", overpriced: "⚠️" };
        const badgeLabel  = badgeLabels[statusClass] || p.status;
        const badgeEmoji_ = badgeEmoji[statusClass]  || "";

        // For online pharmacies, clicking the card opens the medicine search page
        const isOnline   = p.type === "online";
        const deepLink   = isOnline ? buildPharmacyUrl(p.platform, query) : null;
        const typeLabel  = isOnline
            ? `<span style="color:#00f5ff;font-size:0.7rem;font-weight:600;letter-spacing:0.4px;">🌐 ONLINE</span>`
            : `<span style="color:#00ff9d;font-size:0.7rem;font-weight:600;letter-spacing:0.4px;">🏪 STORE</span>`;

        card.innerHTML = `
            <div class="card-platform-icon">${icon}</div>
            <div class="card-body">
                <div class="platform-name">${p.platform}</div>
                <div style="display:flex;align-items:baseline;gap:0.5rem;">
                    <div class="price">₹${price}</div>
                    ${typeLabel}
                </div>
            </div>
            <div class="badge ${statusClass}">${badgeEmoji_} ${badgeLabel}</div>
        `;

        // Clicking an online card opens the medicine search page in a new tab
        if (isOnline && deepLink) {
            card.style.cursor = "pointer";
            card.title = `Open ${p.platform} — search for "${query}"`;
            card.addEventListener("click", () => window.open(deepLink, "_blank", "noopener,noreferrer"));
        }

        // Add subtle staggered animation
        card.style.opacity = "0";
        card.style.transform = "translateY(8px)";
        card.style.transition = `opacity 0.3s ease ${index * 0.05}s, transform 0.3s ease ${index * 0.05}s`;
        requestAnimationFrame(() => {
            card.style.opacity = "1";
            card.style.transform = "translateY(0)";
        });

        resultsContainer.appendChild(card);
    });
}
