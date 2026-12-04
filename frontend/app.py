"""
Streamlit frontend for the Distributed Travel Planner.

Provides a simple UI for:
- Submitting trip requests
- Polling for processing status (via Refresh button)
- Viewing the completed itinerary and estimated costs
"""

import streamlit as st
import requests
import os

# API base URL
API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")


def to_float(val, default=0.0):
    """Safely convert a value to float, handling strings and None."""
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


def submit_trip(destination, origin, num_days, num_travelers, budget, preferences):
    """Submit a trip request to the FastAPI backend."""
    payload = {
        "destination": destination,
        "origin": origin,
        "num_days": num_days,
        "num_travelers": num_travelers,
        "budget": budget,
        "preferences": preferences,
    }
    response = requests.post(f"{API_BASE}/trips", json=payload, timeout=10)
    response.raise_for_status()
    return response.json()


def get_trip_status(trip_id):
    """Fetch trip status and results from the backend."""
    response = requests.get(f"{API_BASE}/trips/{trip_id}", timeout=10)
    response.raise_for_status()
    return response.json()


def main():
    st.set_page_config(page_title="Distributed Travel Planner", page_icon="🗺️")
    st.title("🗺️ Distributed Travel Planner")
    st.markdown(
        "Plan your trip with our distributed backend. "
        "Each category (transportation, hotel, restaurant, attraction) "
        "is processed by an independent worker via RabbitMQ message queue."
    )

    # Initialize session state
    if "trip_id" not in st.session_state:
        st.session_state.trip_id = None
    if "submitted" not in st.session_state:
        st.session_state.submitted = False
    if "poll_count" not in st.session_state:
        st.session_state.poll_count = 0

    # Trip input form
    st.header("Plan Your Trip")

    with st.form("trip_form"):
        col1, col2 = st.columns(2)
        with col1:
            destination = st.text_input("Destination", placeholder="e.g. Chicago")
            origin = st.text_input("Starting Location", placeholder="e.g. New York")
            num_days = st.number_input("Number of Days", min_value=1, max_value=30, value=5)
            num_travelers = st.number_input("Number of Travelers", min_value=1, max_value=10, value=2)
        with col2:
            budget = st.number_input("Total Budget ($)", min_value=0, value=2000)
            st.markdown("**Preferences**")
            prefs_museums = st.checkbox("Museums")
            prefs_outdoor = st.checkbox("Outdoor Activities")
            prefs_restaurants = st.checkbox("Restaurants")
            prefs_attractions = st.checkbox("Attractions")

        submitted = st.form_submit_button("Plan Trip")

    if submitted:
        if not destination or not origin:
            st.error("Please enter both destination and starting location.")
        else:
            preferences = {
                "museums": prefs_museums,
                "outdoor": prefs_outdoor,
                "restaurants": prefs_restaurants,
                "attractions": prefs_attractions,
            }
            try:
                with st.spinner("Submitting trip request..."):
                    result = submit_trip(
                        destination, origin, num_days, num_travelers, budget, preferences
                    )
                st.session_state.trip_id = result["trip_id"]
                st.session_state.submitted = True
                st.session_state.poll_count = 0
                st.success(f"Trip submitted! Trip ID: {result['trip_id']}")
                st.info("Workers are processing your request. The page will auto-refresh to show progress.")
            except Exception as e:
                st.error(f"Failed to submit trip: {str(e)}")

    # Status checking and results
    if st.session_state.submitted and st.session_state.trip_id:
        trip_id = st.session_state.trip_id
        st.info(f"**Trip ID:** {trip_id}")

        try:
            trip = get_trip_status(trip_id)
            status = trip["status"]

            # Status indicator
            if status == "completed":
                st.success("✅ Trip planning complete!")
            elif status == "failed":
                st.error("❌ Trip planning failed.")
            else:
                st.warning(f"⏳ Status: {status} — workers are processing your tasks")
                # Auto-refresh while pending (max ~60 polls = ~3 minutes)
                if st.session_state.poll_count < 60:
                    st.session_state.poll_count += 1
                    import time
                    time.sleep(3)
                    st.rerun()

            # Task results
            st.subheader("Task Results")
            task_results = trip.get("task_results") or {}
            for task_type in ["transportation", "hotel", "restaurant", "attraction"]:
                result = task_results.get(task_type, {})
                task_status = result.get("status", "unknown")
                with st.expander(f"{task_type.title()} — {task_status}"):
                    result_data = result.get("result_data")
                    if result_data:
                        st.json(result_data)
                    elif task_status == "failed":
                        st.text("Task failed")
                    else:
                        st.text("Pending...")

            # Itinerary (only when completed)
            if status == "completed":
                itinerary = trip.get("itinerary")
                if itinerary:
                    st.markdown("---")
                    st.subheader("📅 Day-by-Day Itinerary")
                    st.metric("Estimated Total Cost", f"${to_float(itinerary.get('estimated_total_cost', 0)):,.2f}")

                    cost_breakdown = itinerary.get("cost_breakdown", {})
                    if cost_breakdown:
                        st.markdown("**Cost Breakdown:**")
                        cb_col1, cb_col2, cb_col3, cb_col4 = st.columns(4)
                        with cb_col1:
                            st.metric("Transportation", f"${to_float(cost_breakdown.get('transportation', 0)):,.2f}")
                        with cb_col2:
                            st.metric("Lodging", f"${to_float(cost_breakdown.get('lodging', 0)):,.2f}")
                        with cb_col3:
                            st.metric("Food", f"${to_float(cost_breakdown.get('food', 0)):,.2f}")
                        with cb_col4:
                            st.metric("Attractions", f"${to_float(cost_breakdown.get('attractions', 0)):,.2f}")

                    for day in itinerary.get("day_by_day", []):
                        with st.expander(f"Day {day.get('day')}"):
                            st.write(f"**Daily Total:** ${to_float(day.get('daily_total', 0)):,.2f}")

                            if day.get("transportation"):
                                t = day["transportation"]
                                st.write(f"**Transportation:** {t.get('mode')} from {t.get('from')} to {t.get('to')} — ${to_float(t.get('total_price', 0)):,.2f}")

                            if day.get("hotel"):
                                h = day["hotel"]
                                st.write(f"**Hotel:** {h.get('name')} — {h.get('type')} — ${to_float(h.get('total_price', 0)):,.2f} total — Rating: {h.get('rating')}")

                            if day.get("restaurants"):
                                st.write("**Restaurants:**")
                                for r in day["restaurants"]:
                                    st.write(f"  - {r.get('name')} ({r.get('cuisine')}) — ${to_float(r.get('total_price', 0)):,.2f} — Rating: {r.get('rating')}")

                            if day.get("attractions"):
                                st.write("**Attractions:**")
                                for a in day["attractions"]:
                                    st.write(f"  - {a.get('name')} ({a.get('category')}) — ${to_float(a.get('total_price', 0)):,.2f} — Rating: {a.get('rating')} — {a.get('duration_hours')} hrs")
            elif status == "failed":
                st.error("Trip planning failed. Check task results above for details.")

        except Exception as e:
            st.error(f"Failed to load trip status: {str(e)}")

    # Health check
    st.markdown("---")
    if st.button("Check API Health"):
        try:
            health = requests.get(f"{API_BASE}/health", timeout=5).json()
            st.json(health)
        except Exception as e:
            st.error(f"API not reachable: {str(e)}")


if __name__ == "__main__":
    main()
