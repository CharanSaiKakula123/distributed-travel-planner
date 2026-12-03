"""
FastAPI application entry point.

Creates the FastAPI app, configures CORS so the Streamlit frontend
can call it, and includes all route routers.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import trips, health

app = FastAPI(title="Distributed Travel Planner API", version="1.0.0")

# CORS middleware allows the Streamlit frontend (different port) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to the frontend's origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include route routers
app.include_router(trips.router, prefix="")
app.include_router(health.router, prefix="")


@app.get("/")
def root():
    return {"message": "Distributed Travel Planner API", "docs": "/docs"}
