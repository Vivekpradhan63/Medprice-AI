# 💊 MedPrice AI

<div align="center">
  <h3>Intelligent Medicine Discovery & Price Comparison</h3>
  <p>Find the exact medicines you need, map out the cheapest pharmacies nearby, and get dynamic AI recommendations for alternatives when stock is low.</p>
</div>

---

## 🏆 Hackathon Project Highlights
MedPrice AI completely reimagines the healthcare consumer experience. Instead of guessing if a pharmacy has your prescription in stock, or manually price-shopping online and offline, MedPrice AI aggregates everything into one stunning interface.

1. **AI-Powered Medicine Engine:** Utilizing Large Language Models (LLMs) to dynamically generate and identify alternative medicines if your exact search comes up empty or is too expensive.
2. **Dual-Mode Mapping & Routing:** Integrated Leaflet Maps and OSRM mapping automatically pin local physical pharmacies *and* flag online e-pharmacies. It generates real-time driving routes directly on the interface.
3. **Hyper-Premium UI/UX:** Built with a fully custom "Elegant Silk" aesthetic, incorporating smooth GSAP Scrollytelling animations, frosted glassmorphism, and a highly responsive, cinematic login experience. 
4. **Lightning Fast Backend:** Powered by Python FastAPI, heavily utilizing Pydantic data validation and rapid asynchronous data fetching.

## 🚀 Key Features
- **Scrollytelling Splash Screen:** Gorgeous cinematic entrance leveraging GSAP.
- **Smart Search:** Semantic search capabilities powered by GenAI that understands brand names vs generic compounds.
- **Cost Savings Insights:** Automatically highlights the cheapest options via visual tracking markers on query result cards.
- **Geolocation Context:** Requests the user's location to serve localized OSRM navigation data directly to local pharmacies.
- **Seamless Authentication UI:** Dual-tab (Sign In / Sign Up) fluid UI block allowing for both email and mobile-based registration.

---

## 🛠️ Tech Stack

**Frontend**
* HTML5, Vanilla JavaScript, CSS3
* **GreenSock (GSAP):** For advanced scroll-triggered animations and UI transitions.
* **Leaflet.js:** Advanced dynamic map rendering.
* **Mapbox & OSRM APIs:** Geolocation plotting and turn-by-turn routing vectors.

**Backend**
* **Python 3 / FastAPI:** High-performance async API server.
* **Pydantic:** Robust data formulation and API request validation.
* **Uvicorn:** Production-ready ASGI server.
* **Groq API:** Driving the AI engine for synthetic data mapping and medicine matching.

---

## 💻 How to Run Locally

### 1. Requirements
Ensure you have Python 3.9+ installed and Node.js (optional, if you'd like to use a local live server).

### 2. Setup the Backend
Navigate to the root directory and create a virtual environment:
```bash
python -m venv .venv
```

Activate the environment (Windows):
```bash
.venv\Scripts\activate
```

Install the dependencies:
```bash
pip install -r requirements.txt
```

Start the FastAPI Server:
```bash
cd backend
uvicorn main:app --reload
```
The API will be live on `http://127.0.0.1:8000`.

### 3. Setup the Frontend
The frontend is built natively without Node dependencies. Simply use a live-server tool to serve the `frontend` directory. 
If you have VS Code, simply install the "Live Server" extension, right click `index.html` inside the `frontend` folder, and select "Open with Live Server".

Alternatively, using Python's built-in server:
```bash
cd frontend
python -m http.server 3000
```
Navigate to `http://localhost:3000/login.html` to begin the experience.

---

## 📸 Screenshots & Aesthetic
MedPrice AI rejects the standard "clinical blue" of healthcare apps. It boasts an *Elegant Silk* theme: utilizing deep espresso backgrounds, metallic teal drop shadows, and beautiful Rose-Gold frosted glass to provide users with an ultra-premium, empowering experience while shopping for their health needs.

<br>
<p align="center"><i>Built with 💡 during Hackathon.</i></p>
