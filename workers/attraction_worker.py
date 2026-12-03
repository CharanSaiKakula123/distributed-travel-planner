"""
Attraction Worker.

Finds attractions in the destination city.
Filters by budget proportion allocated to attractions and user category preferences.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json

from common.base_worker import BaseWorker
from common.db_client import get_attractions, get_connection


class AttractionWorker(BaseWorker):
    def __init__(self):
        super().__init__("AttractionWorker", "attraction")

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

        # Allocate ~15% of budget to attractions
        attraction_budget = budget * 0.15
        max_entry_cost_per_day = attraction_budget / (num_days * num_travelers)

        # Map preferences to attraction categories
        pref = json.loads(preferences) if isinstance(preferences, str) else preferences
        preferred_categories = []
        if pref.get("museums"):
            preferred_categories.append("museum")
        if pref.get("outdoor"):
            preferred_categories.append("outdoor")
        if pref.get("attractions"):
            preferred_categories.append("attraction")
        if pref.get("restaurants"):
            preferred_categories.append("attraction")

        # If no specific preference, search all categories
        categories = preferred_categories if preferred_categories else None

        attractions = get_attractions(destination, max_entry_cost_per_day * 2, categories)

        for a in attractions:
            a["total_price"] = round(float(a["entry_cost"]) * num_travelers, 2)

        return {
            "task_type": "attraction",
            "city": destination,
            "budget_allocated": round(attraction_budget, 2),
            "max_entry_cost_per_day": round(max_entry_cost_per_day * 2, 2),
            "options": attractions[:5],
        }


if __name__ == "__main__":
    worker = AttractionWorker()
    worker.start()
