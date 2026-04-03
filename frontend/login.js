/* login.js */

let authMode = "signin"; // "signin" or "signup"

function switchAuthTab(mode) {
    authMode = mode;
    
    const tabSignIn = document.getElementById("tabSignIn");
    const tabSignUp = document.getElementById("tabSignUp");
    const nameField = document.getElementById("nameField");
    const authName = document.getElementById("authName");
    const submitBtn = document.getElementById("authSubmitBtn");
    const formTitle = document.getElementById("formTitle");
    const formSubtitle = document.getElementById("formSubtitle");

    if (mode === "signin") {
        tabSignIn.classList.add("active");
        tabSignUp.classList.remove("active");
        nameField.classList.add("hidden");
        authName.removeAttribute("required");
        submitBtn.textContent = "Sign In";
        formTitle.textContent = "Welcome back";
        formSubtitle.textContent = "Sign in to uncover the best prices.";
    } else {
        tabSignUp.classList.add("active");
        tabSignIn.classList.remove("active");
        nameField.classList.remove("hidden");
        authName.setAttribute("required", "true");
        submitBtn.textContent = "Create Account";
        formTitle.textContent = "Create an account";
        formSubtitle.textContent = "Join us to save up to 80% on prescriptions.";
    }
}

function handleAuthSubmit(e) {
    e.preventDefault();
    
    // Simulate loading
    const btn = document.getElementById("authSubmitBtn");
    const originalText = btn.textContent;
    btn.innerHTML = `<span class="spinner"></span> Processing...`;
    btn.disabled = true;

    // Remove any previous error message
    const oldError = document.getElementById("authError");
    if(oldError) oldError.remove();

    setTimeout(() => {
        const email = document.getElementById("authContact").value.trim();
        const password = document.getElementById("authPassword").value.trim();
        
        // Mock DB in localStorage
        let users = JSON.parse(localStorage.getItem("medprice_accounts") || "[]");
        
        if (authMode === "signup") {
            const name = document.getElementById("authName").value.trim() || "User";
            const exists = users.find(u => u.email === email);
            if (exists) {
                showError("Account already exists. Please Sign In.");
                resetBtn();
                return;
            }
            users.push({ name, email, password });
            localStorage.setItem("medprice_accounts", JSON.stringify(users));
            localStorage.setItem("medprice_user", name.split(" ")[0]);
            window.location.href = "index.html";
        } else {
            const foundUser = users.find(u => u.email === email && u.password === password);
            if (foundUser) {
                localStorage.setItem("medprice_user", foundUser.name.split(" ")[0]);
                window.location.href = "index.html";
            } else {
                showError("Invalid credentials or account not found.");
                resetBtn();
            }
        }
    }, 1200);

    function showError(msg) {
        const btn = document.getElementById("authSubmitBtn");
        const p = document.createElement("p");
        p.id = "authError";
        p.style.color = "#ff3d6b";
        p.style.fontSize = "0.85rem";
        p.style.marginTop = "1rem";
        p.style.textAlign = "center";
        p.textContent = msg;
        btn.parentNode.insertBefore(p, btn.nextSibling);
    }

    function resetBtn() {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

function togglePassword() {
    const passInput = document.getElementById("authPassword");
    const icon = document.getElementById("eyeIcon");
    if (passInput.type === "password") {
        passInput.type = "text";
        icon.innerHTML = `<path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path><line x1="1" y1="1" x2="23" y2="23"></line>`;
    } else {
        passInput.type = "password";
        icon.innerHTML = `<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle>`;
    }
}

// ── GSAP SCROLLYTELLING ANIMATION ───────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
    // Only run if GSAP exists and the DOM elements exist
    if (typeof gsap !== "undefined" && document.getElementById("introLayer")) {
        gsap.registerPlugin(ScrollTrigger);

        const tl = gsap.timeline({
            scrollTrigger: {
                trigger: "#scrollWrapper",
                start: "top top",
                end: "+=2000", /* User scrolls 2000px to play animation */
                scrub: 1,      /* Smooth scrubbing with 1 second lag */
                pin: true,
                anticipatePin: 1
            }
        });

        // 1. Initial State for Text
        gsap.set("#introText", { opacity: 0, scale: 0.5 });
        gsap.set("#bigCapsule", { rotation: 0, xPercent: 0 }); 

        // 2. Rotate Capsule and slide it LEFT
        tl.to("#bigCapsule", {
            rotation: -45, // Match emoji angle
            xPercent: -65, // slide left
            duration: 1
        })
        // 3. Text slides out from behind the capsule to the RIGHT
        .to("#introText", {
            opacity: 1,
            xPercent: 55, // slide right
            scale: 1,
            duration: 1.5,
            ease: "back.out(1.7)"
        }, "<0.5") 
        
        // 4. Shrink both elements BY moving the Anchor to top-left corner
        .to("#introAnchor", {
            scale: 0.35, // match h1 font equivalent scale
            x: "-38vw",
            y: "-38vh",
            duration: 1.5,
            ease: "power2.inOut"
        }, "+=0.5") 
        
        // 5. Fade out the dark intro layer and fly in the main login layer seamlessly
        .to("#introLayer", {
            opacity: 0,
            duration: 0.5
        })
        .to("#mainLoginContent", {
            opacity: 1,
            duration: 0.5
        }, "<")
        // Simultaneously fade back IN the native UI elements so the logo persists!
        .to("#finalIcon", {
            opacity: 1,
            duration: 0.2
        }, "<");
    }
});
