"""
Aggregator.

Waits for all 4 worker tasks to complete for a trip, then combines
the results into a day-by-day itinerary with estimated total cost.

The aggregator:
1. Polls PostgreSQL task_results for all 4 task types
2. When all are completed, combines them into an itinerary
3. Distributes attractions and restaurants across days
4. Calculates estimated total cost (transport + lodging + food + attractions)
5. Saves to itineraries table and updates trip status to 'completed'
"""

import sys
import os
import time
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "workers"))

from common.db_client import get_connection


TASK_TYPES = ["transportation", "hotel", "restaurant", "attraction"]
POLL_INTERVAL = 3  # seconds
MAX_WAIT = 300  # 5 minutes max wait


def get_task_statuses(trip_id):
    """Fetch status of all task results for a trip."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT task_type, status FROM task_results WHERE trip_id = %s",
            (trip_id,),
        )
        rows = cur.fetchall()
        return {row[0]: row[1] for row in rows}
    finally:
        conn.close()


def get_task_results(trip_id):
    """Fetch all task result data for a trip."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT task_type, result_data FROM task_results WHERE trip_id = %s",
            (trip_id,),
        )
        rows = cur.fetchall()
        return {row[0]: row[1] for row in rows}
    finally:
        conn.close()


def get_trip(trip_id):
    """Fetch trip details."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT destination, num_days, num_travelers, budget FROM trips WHERE id = %s",
            (trip_id,),
        )
        row = cur.fetchone()
        if not row:
            return None
        return {"destination": row[0], "num_days": row[1], "num_travelers": row[2], "budget": float(row[3])}
    finally:
        conn.close()


def wait_for_all_tasks(trip_id):
    """Poll until all 4 task types are completed or failed."""
    start = time.time()
    while time.time() - start < MAX_WAIT:
        statuses = get_task_statuses(trip_id)
        completed = sum(1 for s in statuses.values() if s == "completed")
        failed = sum(1 for s in statuses.values() if s == "failed")

        if completed == len(TASK_TYPES):
            return True, statuses
        if completed + failed == len(TASK_TYPES) and failed > 0:
            # Some failed but all have been processed
            return True, statuses

        time.sleep(POLL_INTERVAL)

    return False, get_task_statuses(trip_id)


def build_day_by_day_itinerary(trip, results):
    """
    Build a day-by-day itinerary from worker results.

    Distributes attractions and restaurants across days,
    places transportation on day 1, and hotels as lodging for all nights.
    """
    num_days = trip["num_days"]
    num_travelers = trip["num_travelers"]

    transport = results.get("transportation", {})
    hotel = results.get("hotel", {})
    restaurants = results.get("restaurant", {})
    attractions = results.get("attraction", {})

    transport_options = transport.get("options", []) if transport else []
    hotel_options = hotel.get("options", []) if hotel else []
    restaurant_options = restaurants.get("options", []) if restaurants else []
    attraction_options = attractions.get("options", []) if attractions else []

    # Select best options (first = highest rated / cheapest)
    best_transport = transport_options[0] if transport_options else None
    best_hotel = hotel_options[0] if hotel_options else None

    day_by_day = []
    total_transport_cost = 0
    total_hotel_cost = 0
    total_food_cost = 0
    total_attraction_cost = 0

    if best_transport:
        total_transport_cost = float(best_transport.get("total_price", 0))

    if best_hotel:
        num_nights = max(num_days - 1, 1)
        total_hotel_cost = float(best_hotel.get("total_price", 0))

    # Distribute attractions and restaurants across days
    attractions_per_day = max(len(attraction_options) // num_days, 1)
    restaurants_per_day = max(len(restaurant_options) // num_days, 1)

    for day in range(1, num_days + 1):
        day_attractions = []
        day_restaurants = []

        start_idx = (day - 1) * attractions_per_day
        for i in range(start_idx, min(start_idx + attractions_per_day, len(attraction_options))):
            a = attraction_options[i]
            day_attractions.append({
                "name": a.get("name"),
                "category": a.get("category"),
                "entry_cost": float(a.get("entry_cost", 0)),
                "rating": float(a.get("rating", 0)),
                "duration_hours": float(a.get("duration_hours", 0)),
                "total_price": float(a.get("total_price", 0)),
            })
            total_attraction_cost += float(a.get("total_price", 0))

        start_idx = (day - 1) * restaurants_per_day
        for i in range(start_idx, min(start_idx + restaurants_per_day, len(restaurant_options))):
            r = restaurant_options[i]
            day_restaurants.append({
                "name": r.get("name"),
                "cuisine": r.get("cuisine"),
                "estimated_cost": float(r.get("estimated_cost", 0)),
                "rating": float(r.get("rating", 0)),
                "total_price": float(r.get("total_price", 0)),
            })
            total_food_cost += float(r.get("total_price", 0))

        day_entry = {
            "day": day,
            "transportation": (
                {
                    "mode": best_transport.get("mode"),
                    "from": best_transport.get("origin"),
                    "to": best_transport.get("destination"),
                    "price": float(best_transport.get("price", 0)),
                    "duration_hours": float(best_transport.get("duration_hours", 0)),
                    "total_price": float(best_transport.get("total_price", 0)),
                }
                if day == 1 and best_transport else None
            ),
            "hotel": (
                {
                    "name": best_hotel.get("name"),
                    "price_per_night": float(best_hotel.get("price_per_night", 0)),
                    "rating": float(best_hotel.get("rating", 0)),
                    "type": best_hotel.get("type"),
                    "total_price": float(best_hotel.get("total_price", 0)),
                }
                if best_hotel else None
            ),
            "restaurants": day_restaurants,
            "attractions": day_attractions,
            "daily_total": round(
                (float(best_transport.get("total_price", 0)) if day == 1 and best_transport else 0)
                + (float(best_hotel.get("total_price", 0)) / max(num_days - 1, 1) if best_hotel else 0)
                + sum(r.get("total_price", 0) for r in day_restaurants)
                + sum(a.get("total_price", 0) for a in day_attractions),
                2,
            ),
        }
        day_by_day.append(day_entry)

    estimated_total_cost = round(
        total_transport_cost + total_hotel_cost + total_food_cost + total_attraction_cost, 2
    )

    return {
        "day_by_day": day_by_day,
        "estimated_total_cost": estimated_total_cost,
        "cost_breakdown": {
            "transportation": round(total_transport_cost, 2),
            "lodging": round(total_hotel_cost, 2),
            "food": round(total_food_cost, 2),
            "attractions": round(total_attraction_cost, 2),
        },
    }


def aggregate(trip_id):
    """Main aggregation logic for a trip."""
    print(f"[Aggregator] Waiting for tasks to complete for trip {trip_id}...")

    success, statuses = wait_for_all_tasks(trip_id)

    if not success:
        print(f"[Aggregator] Timeout waiting for tasks for trip {trip_id}")
        return False

    # Check if all tasks completed successfully
    all_completed = all(s == "completed" for s in statuses.values())
    if not all_completed:
        print(f"[Aggregator] Some tasks failed for trip {trip_id}: {statuses}")
        # Still try to aggregate whatever we have

    results = get_task_results(trip_id)
    trip = get_trip(trip_id)

    if not trip:
        print(f"[Aggregator] Trip {trip_id} not found")
        return False

    itinerary = build_day_by_day_itinerary(trip, results)

    # Save to PostgreSQL
    from api.services.db import create_itinerary, update_trip_status

    create_itinerary(
        trip_id=trip_id,
        day_by_day=itinerary["day_by_day"],
        estimated_total_cost=itinerary["estimated_total_cost"],
    )

    update_trip_status(trip_id, "completed")

    print(f"[Aggregator] Trip {trip_id} completed. Total cost: ${itinerary['estimated_total_cost']}")
    return True


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python aggregator.py <trip_id>")
        sys.exit(1)

    trip_id = sys.argv[1]
    aggregate(trip_id)
