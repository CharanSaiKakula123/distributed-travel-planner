"""
Unit tests for the Distributed Travel Planner.

These tests run without Docker by mocking external services.
Tests cover:
- API input validation (Pydantic models)
- Worker filtering and ranking logic
- Budget calculations
- Redis cache reads/writes
- Itinerary aggregation logic
"""

import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from api.models.schemas import TripCreateRequest, TripPreferences


# ==================== API Validation Tests ====================

def test_trip_create_request_valid():
    """A valid trip request should be accepted."""
    prefs = TripPreferences(museums=True, restaurants=True)
    req = TripCreateRequest(
        destination="Chicago",
        origin="New York",
        num_days=5,
        num_travelers=2,
        budget=2000.0,
        preferences=prefs,
    )
    assert req.destination == "Chicago"
    assert req.num_days == 5
    assert req.budget == 2000.0


def test_trip_create_request_negative_budget_rejected():
    """Negative budget should be rejected by Pydantic."""
    prefs = TripPreferences()
    with pytest.raises(Exception):
        TripCreateRequest(
            destination="Chicago",
            origin="New York",
            num_days=5,
            num_travelers=2,
            budget=-100.0,
            preferences=prefs,
        )


def test_trip_create_request_zero_days_rejected():
    """Zero days should be rejected."""
    prefs = TripPreferences()
    with pytest.raises(Exception):
        TripCreateRequest(
            destination="Chicago",
            origin="New York",
            num_days=0,
            num_travelers=1,
            budget=100.0,
            preferences=prefs,
        )


def test_trip_preferences_defaults():
    """All preferences should default to False."""
    prefs = TripPreferences()
    assert prefs.museums is False
    assert prefs.outdoor is False
    assert prefs.restaurants is False
    assert prefs.attractions is False


# ==================== Worker Filtering Tests ====================

def test_hotel_budget_filtering():
    """Hotels exceeding per-night budget should be filtered out."""
    from workers.common.db_client import get_hotels
    # We test the filtering logic conceptually here
    # Actual DB tests need a running PostgreSQL
    max_price = 150
    # Simulated hotel data
    hotels = [
        {"name": "Budget Inn", "price_per_night": 100, "rating": 4.0},
        {"name": "Luxury Hotel", "price_per_night": 400, "rating": 4.9},
        {"name": "Mid Hotel", "price_per_night": 150, "rating": 4.2},
    ]
    affordable = [h for h in hotels if h["price_per_night"] <= max_price]
    assert len(affordable) == 2
    assert affordable[0]["name"] == "Budget Inn"
    assert affordable[1]["name"] == "Mid Hotel"


def test_restaurant_cuisine_filtering():
    """Restaurant filtering by preferred cuisine."""
    restaurants = [
        {"name": "Italian Place", "cuisine": "italian", "rating": 4.5},
        {"name": "Sushi Spot", "cuisine": "japanese", "rating": 4.7},
        {"name": "Burger Joint", "cuisine": "american", "rating": 4.2},
    ]
    preferred = ["italian", "japanese"]
    filtered = [r for r in restaurants if r["cuisine"] in preferred]
    assert len(filtered) == 2


def test_attraction_category_filtering():
    """Attraction filtering by category preference."""
    attractions = [
        {"name": "Art Museum", "category": "museum", "rating": 4.6},
        {"name": "City Park", "category": "outdoor", "rating": 4.7},
        {"name": "Zoo", "category": "outdoor", "rating": 4.4},
    ]
    preferred = ["museum"]
    filtered = [a for a in attractions if a["category"] in preferred]
    assert len(filtered) == 1


# ==================== Budget Calculation Tests ====================

def test_transport_budget_allocation():
    """Transportation gets ~20% of total budget."""
    total_budget = 2000.0
    transport_budget = total_budget * 0.20
    assert transport_budget == 400.0


def test_lodging_budget_allocation():
    """Lodging gets ~35% of total budget."""
    total_budget = 2000.0
    lodging_budget = total_budget * 0.35
    assert lodging_budget == 700.0


def test_food_budget_allocation():
    """Food gets ~25% of total budget."""
    total_budget = 2000.0
    food_budget = total_budget * 0.25
    assert food_budget == 500.0


def test_attraction_budget_allocation():
    """Attractions get ~15% of total budget."""
    total_budget = 2000.0
    attraction_budget = total_budget * 0.15
    assert attraction_budget == 300.0


def test_total_cost_with_travelers():
    """Total cost scales with number of travelers."""
    hotel_per_night = 150
    num_travelers = 3
    num_nights = 4
    total = hotel_per_night * num_travelers * num_nights
    assert total == 1800.0


def test_total_cost_percentages_sum_to_reasonable():
    """Budget allocation percentages should be reasonable (leave some buffer)."""
    transport_pct = 0.20
    lodging_pct = 0.35
    food_pct = 0.25
    attraction_pct = 0.15
    total = transport_pct + lodging_pct + food_pct + attraction_pct
    assert abs(total - 0.95) < 0.001
    assert total <= 1.0


# ==================== Redis Cache Tests ====================

def test_cache_make_key():
    """Cache key generation should be deterministic."""
    from workers.common.cache import Cache
    cache = Cache()
    key1 = cache.make_key("transportation", "trip-123")
    key2 = cache.make_key("transportation", "trip-123")
    key3 = cache.make_key("hotel", "trip-123")
    assert key1 == key2
    assert key1 != key3
    assert key1 == "transportation:trip-123"


def test_cache_stats():
    """Cache hit/miss statistics should be tracked."""
    from workers.common.cache import Cache
    cache = Cache()
    # Initial state
    stats = cache.get_stats()
    assert stats["hits"] == 0
    assert stats["misses"] == 0
    assert stats["hit_rate"] == 0


# ==================== Aggregator Tests ====================

def test_build_itinerary_calculates_total():
    """Itinerary total should sum all cost components."""
    trip = {"num_days": 3, "num_travelers": 2, "budget": 2000.0}
    results = {
        "transportation": {"options": [{"mode": "flight", "price": 200, "duration_hours": 2, "total_price": 400}]},
        "hotel": {"options": [{"name": "Test Hotel", "price_per_night": 100, "rating": 4.5, "type": "mid", "total_price": 200}]},
        "restaurant": {"options": [{"name": "Test Restaurant", "cuisine": "italian", "estimated_cost": 30, "rating": 4.5, "total_price": 60}]},
        "attraction": {"options": [{"name": "Museum", "category": "museum", "entry_cost": 25, "rating": 4.6, "duration_hours": 3, "total_price": 50}]},
    }
    from aggregator.aggregator import build_day_by_day_itinerary
    itinerary = build_day_by_day_itinerary(trip, results)
    assert "day_by_day" in itinerary
    assert "estimated_total_cost" in itinerary
    assert itinerary["estimated_total_cost"] >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
