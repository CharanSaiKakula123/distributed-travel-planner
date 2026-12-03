"""
Streamlit frontend for the Distributed Travel Planner.

Provides a simple UI for:
- Submitting trip requests
- Polling for processing status
- Viewing the completed itinerary and estimated costs
"""

import streamlit as st
import requests
import time
import os
import json

# API base URL
API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")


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
        "is processed by an independent worker."
    )

    # Initialize session state
    if "trip_id" not in st.session_state:
        st.session_state.trip_id = None
    if "submitted" not in st.session_state:
        st.session_state.submitted = False
    if "completed" not in st.session_state:
        st.session_state.completed = False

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
                st.session_state.completed = False
                st.success(f"Trip submitted! Trip ID: {result['trip_id']}")
            except Exception as e:
                st.error(f"Failed to submit trip: {str(e)}")

    # Status polling and results
    if st.session_state.submitted and st.session_state.trip_id:
        trip_id = st.session_state.trip_id
        st.info(f"Trip ID: {trip_id}")

        if not st.session_state.completed:
            status_placeholder = st.empty()
            progress_bar = st.progress(0)

            # Poll for status
            for i in range(60):  # Poll up to ~3 minutes
                try:
                    trip = get_trip_status(trip_id)
                    status = trip["status"]
                    status_placeholder.text(f"Status: {status}")

                    if status == "completed":
                        st.session_state.completed = True
                        progress_bar.progress(100)
                        st.success("Trip planning complete!")
                        st.experimental_rerun()
                    elif status == "failed":
                        st.error("Trip planning failed.")
                        st.session_state.completed = True
                        st.experimental_rerun()
                    else:
                        progress_bar.progress(min((i + 1) / 60, 0.9))
                        time.sleep(3)
                except Exception as e:
                    status_placeholder.text(f"Error checking status: {str(e)}")
                    time.sleep(3)

        # Display results
        if st.session_state.completed:
            try:
                trip = get_trip_status(trip_id)
                st.header("Your Trip Itinerary")

                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Destination", trip["destination"])
                with col2:
                    st.metric("Days", trip["num_days"])
                with col3:
                    st.metric("Travelers", trip["num_travelers"])
                with col4:
                    st.metric("Budget", f"${trip['budget']:,.2f}")

                st.markdown("---")

                # Task results
                st.subheader("Task Results")
                task_results = trip.get("task_results") or {}
                for task_type in ["transportation", "hotel", "restaurant", "attraction"]:
                    result = task_results.get(task_type, {})
                    status = result.get("status", "unknown")
                    with st.expander(f"{task_type.title()} — {status}"):
                        result_data = result.get("result_data")
                        if result_data:
                            st.json(result_data)
                        else:
                            st.text("No results available")

                # Itinerary
                itinerary = trip.get("itinerary")
                if itinerary:
                    st.markdown("---")
                    st.subheader("Day-by-Day Itinerary")
                    st.metric("Estimated Total Cost", f"${itinerary.get('estimated_total_cost', 0):,.2f}")

                    cost_breakdown = itinerary.get("cost_breakdown", {})
                    if cost_breakdown:
                        st.markdown("**Cost Breakdown:**")
                        cb_col1, cb_col2, cb_col3, cb_col4 = st.columns(4)
                        with cb_col1:
                            st.metric("Transportation", f"${cost_breakdown.get('transportation', 0):,.2f}")
                        with cb_col2:
                            st.metric("Lodging", f"${cost_breakdown.get('lodging', 0):,.2f}")
                        with cb_col3:
                            st.metric("Food", f"${cost_breakdown.get('food', 0):,.2f}")
                        with cb_col4:
                            st.metric("Attractions", f"${cost_breakdown.get('attractions', 0):,.2f}")

                    for day in itinerary.get("day_by_day", []):
                        with st.expander(f"Day {day.get('day')}"):
                            st.write(f"**Daily Total:** ${day.get('daily_total', 0):,.2f}")

                            if day.get("transportation"):
                                t = day["transportation"]
                                st.write(f"**Transportation:** {t.get('mode')} from {t.get('from')} to {t.get('to')} — ${t.get('total_price', 0):,.2f}")

                            if day.get("hotel"):
                                h = day["hotel"]
                                st.write(f"**Hotel:** {h.get('name')} — {h.get('type')} — ${h.get('total_price', 0):,.2f} total — Rating: {h.get('rating')}")

                            if day.get("restaurants"):
                                st.write("**Restaurants:**")
                                for r in day["restaurants"]:
                                    st.write(f"  - {r.get('name')} ({r.get('cuisine')}) — ${r.get('total_price', 0):,.2f} — Rating: {r.get('rating')}")

                            if day.get("attractions"):
                                st.write("**Attractions:**")
                                for a in day["attractions"]:
                                    st.write(f"  - {a.get('name')} ({a.get('category')}) — ${a.get('total_price', 0):,.2f} — Rating: {a.get('rating')} — {a.get('duration_hours')} hrs")
            except Exception as e:
                st.error(f"Failed to load results: {str(e)}")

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
