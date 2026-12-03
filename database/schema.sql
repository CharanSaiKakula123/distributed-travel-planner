-- PostgreSQL schema for the Distributed Travel Planner
-- Run this once when the database container starts

-- Curated travel dataset tables

-- Transportation options between cities
CREATE TABLE IF NOT EXISTS transportation (
    id SERIAL PRIMARY KEY,
    city VARCHAR(100) NOT NULL,
    origin VARCHAR(100) NOT NULL,
    destination VARCHAR(100) NOT NULL,
    mode VARCHAR(20) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    duration_hours DECIMAL(5,2) NOT NULL
);

-- Hotel options by city
CREATE TABLE IF NOT EXISTS hotels (
    id SERIAL PRIMARY KEY,
    city VARCHAR(100) NOT NULL,
    name VARCHAR(100) NOT NULL,
    price_per_night DECIMAL(10,2) NOT NULL,
    rating DECIMAL(3,2) NOT NULL,
    type VARCHAR(20) NOT NULL
);

-- Restaurant options by city
CREATE TABLE IF NOT EXISTS restaurants (
    id SERIAL PRIMARY KEY,
    city VARCHAR(100) NOT NULL,
    name VARCHAR(100) NOT NULL,
    cuisine VARCHAR(50) NOT NULL,
    price_level INTEGER NOT NULL,
    rating DECIMAL(3,2) NOT NULL,
    estimated_cost DECIMAL(10,2) NOT NULL
);

-- Attraction options by city
CREATE TABLE IF NOT EXISTS attractions (
    id SERIAL PRIMARY KEY,
    city VARCHAR(100) NOT NULL,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    entry_cost DECIMAL(10,2) NOT NULL,
    rating DECIMAL(3,2) NOT NULL,
    duration_hours DECIMAL(5,2) NOT NULL
);

-- Trip requests submitted by users
CREATE TABLE IF NOT EXISTS trips (
    id VARCHAR(36) PRIMARY KEY,
    destination VARCHAR(100) NOT NULL,
    origin VARCHAR(100) NOT NULL,
    num_days INTEGER NOT NULL,
    num_travelers INTEGER NOT NULL,
    budget DECIMAL(10,2) NOT NULL,
    preferences TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Individual task results from workers (transportation, hotel, restaurant, attraction)
CREATE TABLE IF NOT EXISTS task_results (
    id SERIAL PRIMARY KEY,
    trip_id VARCHAR(36) NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    task_type VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    result_data JSONB,
    error_message TEXT,
    retry_count INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE(trip_id, task_type)
);

-- Final aggregated itineraries
CREATE TABLE IF NOT EXISTS itineraries (
    trip_id VARCHAR(36) PRIMARY KEY REFERENCES trips(id) ON DELETE CASCADE,
    day_by_day JSONB NOT NULL,
    estimated_total_cost DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_transportation_city ON transportation(city);
CREATE INDEX IF NOT EXISTS idx_hotels_city ON hotels(city);
CREATE INDEX IF NOT EXISTS idx_restaurants_city ON restaurants(city);
CREATE INDEX IF NOT EXISTS idx_attractions_city ON attractions(city);
CREATE INDEX IF NOT EXISTS idx_trips_status ON trips(status);
CREATE INDEX IF NOT EXISTS idx_task_results_trip_id ON task_results(trip_id);
CREATE INDEX IF NOT EXISTS idx_task_results_type ON task_results(task_type);
