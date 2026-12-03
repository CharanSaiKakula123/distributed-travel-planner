"""
Trip routes: POST /trips and GET /trips/{trip_id}.

POST /trips:
- Validates the request with Pydantic
- Generates a unique trip ID
- Saves the trip request to PostgreSQL with status 'pending'
- Creates task_result records for all 4 worker types
- Publishes 4 task messages to RabbitMQ (one per worker type)
- Returns the trip ID to the frontend

GET /trips/{trip_id}:
- Fetches the trip record from PostgreSQL
- Fetches all task results and the itinerary
- Returns the full trip status and results
"""

from fastapi import APIRouter, HTTPException
from uuid import uuid4
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.models.schemas import TripCreateRequest, TripResponse, TripStatusResponse
from api.services import db, rabbitmq
from aggregator.aggregator import aggregate

router = APIRouter()

TASK_TYPES = ["transportation", "hotel", "restaurant", "attraction"]


@router.post("/trips", response_model=TripResponse)
def create_trip(request: TripCreateRequest):
    """Create a new trip request and publish tasks to workers."""
    trip_id = str(uuid4())

    # Save trip request to PostgreSQL
    db.create_trip(
        trip_id=trip_id,
        destination=request.destination,
        origin=request.origin,
        num_days=request.num_days,
        num_travelers=request.num_travelers,
        budget=request.budget,
        preferences=request.preferences.dict(),
    )

    # Create pending task_result records
    for task_type in TASK_TYPES:
        db.create_task_result(trip_id, task_type)

    # Publish tasks to RabbitMQ for workers to consume
    rabbitmq.publish_all_tasks(trip_id)

    return TripResponse(
        trip_id=trip_id,
        status="pending",
        message="Trip request submitted. Tasks published to workers.",
    )


@router.get("/trips/{trip_id}", response_model=TripStatusResponse)
def get_trip_status(trip_id: str):
    """Retrieve trip status, task results, and itinerary if complete.

    Auto-triggers aggregation when all 4 worker tasks are completed
    but no itinerary has been generated yet.
    """
    trip = db.get_trip(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail=f"Trip {trip_id} not found")

    task_results = db.get_task_results(trip_id)
    itinerary = db.get_itinerary(trip_id)

    # Auto-trigger aggregation if all tasks completed but no itinerary yet
    if itinerary is None:
        all_completed = all(
            r.get("status") == "completed"
            for r in (task_results or {}).values()
        )
        if all_completed and len(task_results or {}) == len(TASK_TYPES):
            aggregate(trip_id)
            itinerary = db.get_itinerary(trip_id)

    return TripStatusResponse(
        trip_id=trip["id"],
        destination=trip["destination"],
        origin=trip["origin"],
        num_days=trip["num_days"],
        num_travelers=trip["num_travelers"],
        budget=float(trip["budget"]),
        preferences=json.loads(trip["preferences"]) if isinstance(trip["preferences"], str) else trip["preferences"],
        status=trip["status"],
        created_at=trip["created_at"],
        updated_at=trip["updated_at"],
        itinerary=itinerary,
        task_results=task_results,
    )
