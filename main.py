# Redirects FastAPI's app to the backend directory
# This allows 'uvicorn main:app --reload' to work from the project root!
from backend.main import app
