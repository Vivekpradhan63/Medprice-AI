/**
 * script.js — MedPrice AI
 * Core search logic. Passes both prices AND the query to the map
 * so popup deep-links can include the medicine name.
 */

// ── SMART PRESCRIPTION SCANNER ─────────────────────────────────────────────
let medicineCart = [];

function handlePrescriptionUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    const overlay = document.getElementById("scannerOverlay");
    const preview = document.getElementById("scannedImagePreview");
    
    // Show image
    const reader = new FileReader();
    reader.onload = (e) => {
        preview.src = e.target.result;
        overlay.classList.remove("hidden");
        
        // Mock 2.5s AI Processing
        setTimeout(() => {
            overlay.classList.add("hidden");
            // Auto-extract and populate cart!
            const extracted = ["Amoxicillin", "Paracetamol", "Cetirizine"];
            extracted.forEach(med => {
                if (!medicineCart.includes(med)) medicineCart.push(med);
            });
            renderCart();
        }, 2500);
    };
    reader.readAsDataURL(file);
}

function addMedicineToCart() {
    const box = document.getElementById("searchBox");
    const val = box ? box.value.trim() : "";
    if (!val) {
        // Shake animation
        const wrapper = document.getElementById("searchSection");
        if (wrapper) {
            wrapper.style.animation = "none";
            wrapper.offsetHeight; // reflow
            wrapper.style.animation = "shake 0.35s ease";
        }
        return;
    }
    if (!medicineCart.includes(val)) {
        medicineCart.push(val);
        renderCart();
    }
    box.value = "";
}

function renderCart() {
    const container = document.getElementById("cartContainer");
    const list = document.getElementById("cartList");
    list.innerHTML = "";
    
    if (medicineCart.length === 0) {
        container.classList.add("hidden");
        return;
    }
    
    container.classList.remove("hidden");
    medicineCart.forEach((med, index) => {
        const chip = document.createElement("div");
        chip.className = "presc-chip fade-in-up active";
        chip.style.animationDelay = `${index * 0.05}s`;
        chip.style.cssText = `display: flex; align-items: center; cursor: default; border: 1px solid var(--cyan);`;
        
        chip.innerHTML = `
            ${med}
            <button class="cart-remove" onclick="removeFromCart('${med}')">&times;</button>
        `;
        list.appendChild(chip);
    });
}

function removeFromCart(med) {
    medicineCart = medicineCart.filter(m => m !== med);
    renderCart();
}

function showLoading() {
    document.getElementById("loadingState")?.classList.remove("hidden");
    document.getElementById("mapOverlay")?.classList.remove("hidden");
}

function hideLoading() {
    document.getElementById("loadingState")?.classList.add("hidden");
    document.getElementById("mapOverlay")?.classList.add("hidden");
}

function clearResults() {
    document.getElementById("results").innerHTML = "";
    document.getElementById("emptyState")?.classList.add("hidden");
}

// ── BATCH SEARCH ─────────────────────────────────────────────────────────────
async function searchAllMedicines() {
    if (medicineCart.length === 0) return;

    clearResults();
    showLoading();

    console.log(`[MedPrice AI] 🔍 Batch Searching: [${medicineCart.join(", ")}]`);

    try {
        await new Promise(r => setTimeout(r, 400)); // brief AI feel
        
        let allMapPrices = [];
        // Sequential or parallel fetch. Parallel is faster.
        const promises = medicineCart.map(async (query, index) => {
            const url = `${API_BASE_URL}/search?query=${encodeURIComponent(query)}`;
            const res = await fetch(url);
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            const data = await res.json();
            
            // Pass query to displayResults using the append flag
            if (typeof displayResults === "function") {
                displayResults(data, query, index !== 0); 
            }
            if (data.prices) {
                // Annotate prices so map markers know what medicine this is natively if needed
                data.prices.forEach(p => p.medicineQuery = query);
                allMapPrices.push(...data.prices);
            }
            return data;
        });

        await Promise.all(promises);

        if (typeof updateMapMarkers === "function") {
            updateMapMarkers(allMapPrices, "Prescription Order");
        }

    } catch (err) {
        console.error("[MedPrice AI] ❌", err);
        const empty = document.getElementById("emptyState");
        if (empty) {
            empty.textContent = "⚠️ Connection failed. Is the backend running? " + err;
            empty.classList.remove("hidden");
        }
    } finally {
        hideLoading();
    }
}

// ── EVENT LISTENERS ──────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
    const box = document.getElementById("searchBox");
    const addBtn = document.getElementById("addMedButton");

    box?.addEventListener("keypress", (e) => {
        if (e.key === "Enter") { e.preventDefault(); addMedicineToCart(); }
    });

    addBtn?.addEventListener("click", (e) => { e.preventDefault(); addMedicineToCart(); });

    // Check if user is logged in
    const user = localStorage.getItem("medprice_user");
    if (user) {
        const authTriggerText = document.getElementById("authTriggerText");
        const authTriggerBtn = document.getElementById("authTriggerBtn");
        if (authTriggerText && authTriggerBtn) {
            authTriggerText.textContent = `Hi, ${user}`;
            authTriggerBtn.style.background = "rgba(16, 185, 129, 0.1)";
            authTriggerBtn.style.borderColor = "rgba(16, 185, 129, 0.4)";
            authTriggerBtn.style.color = "var(--success)";
            authTriggerBtn.style.cursor = "default";
            authTriggerBtn.style.pointerEvents = "none";
            authTriggerBtn.href = "#";
            
            // Create separate logout button
            const logoutBtn = document.createElement("button");
            logoutBtn.innerHTML = "Log Out";
            logoutBtn.className = "auth-header-btn";
            logoutBtn.style.background = "rgba(239, 68, 68, 0.08)";
            logoutBtn.style.borderColor = "rgba(239, 68, 68, 0.25)";
            logoutBtn.style.color = "rgba(239, 68, 68, 0.9)";
            logoutBtn.style.padding = "0.5rem 1rem";
            logoutBtn.style.width = "100%";
            logoutBtn.style.justifyContent = "center";
            logoutBtn.onclick = () => {
                localStorage.removeItem("medprice_user");
                window.location.reload();
            };
            
            const footer = document.getElementById("sidebarFooter");
            if (footer) {
                footer.appendChild(logoutBtn);
            }
        }
    }
});
