"""
Restaurant Worker.

Finds restaurants in the destination city.
Filters by budget proportion allocated to food and user cuisine preferences.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json

from common.base_worker import BaseWorker
from common.db_client import get_restaurants, get_connection


class RestaurantWorker(BaseWorker):
    def __init__(self):
        super().__init__("RestaurantWorker", "restaurant")

    def _fetch_and_filter(self, trip_id):
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT destination, num_days, num_travelers, budget, preferences FROM trips WHERE id = %s",
                (trip_id,),
            )
            row = cur.fetchone()
        finally:
            conn.close()

        if not row:
            return None

        destination, num_days, num_travelers, budget, preferences = row
        budget = float(budget)

        # Allocate ~25% of budget to food
        food_budget = budget * 0.25
        max_cost_per_meal = food_budget / (num_days * num_travelers * 3)  # 3 meals/day

        # Map preferences to cuisine types
        pref = json.loads(preferences) if isinstance(preferences, str) else preferences
        preferred_cuisines = []
        if pref.get("restaurants"):
            # When restaurants preferred, include all cuisines (no cuisine filter)
            preferred_cuisines = None
        elif pref.get("museums") or pref.get("outdoor") or pref.get("attractions"):
            # General cuisine preference
            preferred_cuisines = None

        restaurants = get_restaurants(destination, max_cost_per_meal * 3, preferred_cuisines)

        for r in restaurants:
            r["total_price"] = round(float(r["estimated_cost"]) * num_travelers, 2)

        return {
            "task_type": "restaurant",
            "city": destination,
            "budget_allocated": round(food_budget, 2),
            "max_cost_per_meal": round(max_cost_per_meal * 3, 2),
            "options": restaurants[:5],
        }


if __name__ == "__main__":
    worker = RestaurantWorker()
    worker.start()
