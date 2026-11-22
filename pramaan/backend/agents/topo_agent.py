#!/usr/bin/env python3
"""
backend/agents/topo_agent.py
----------------------------
Topographic Suitability & Drainage Validation Agent for WDC-PMKSY 2.0.
Performs spatial queries using PostGIS functions (ST_DWithin, ST_Distance, ST_Intersects)
against Digital Elevation Models (DEM) and natural stream networks.

Evaluates:
- Terrain slope (degrees): Low slopes (0-7°) ideal for check dams/farm ponds;
  steep slopes (> 15°) flagged as engineering/geotag anomalies.
- Distance to nearest natural drainage line (meters): Must be directly inside or near (<= 50m)
  natural stream channels to catch real runoff.
"""

import os
import math
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

USE_MOCK_POSTGIS = os.getenv("USE_MOCK_POSTGIS", "true").lower() in ("true", "1", "yes")

# Try to import DB connection from database module
try:
    from db.database import get_db_connection, is_postgis_available
except ImportError:
    try:
        from backend.db.database import get_db_connection, is_postgis_available
    except ImportError:
        get_db_connection = None
        is_postgis_available = lambda: False


# Known Chitradurga / Karnataka watershed boundary points for deterministic mock queries
MOCK_VALLEY_POINTS = [
    {"lat": 14.2262, "lon": 76.3982, "slope": 2.4, "elevation": 612.0, "dist": 12.0, "stream": "Vedavati Micro-Stream Trunk"},
    {"lat": 14.2302, "lon": 76.4051, "slope": 1.8, "elevation": 598.0, "dist": 35.0, "stream": "Vedavati Micro-Stream Trunk"},
    {"lat": 14.2298, "lon": 76.3942, "slope": 3.5, "elevation": 625.0, "dist": 45.0, "stream": "Northern Gully Tributary"},
    {"lat": 14.2192, "lon": 76.3972, "slope": 2.1, "elevation": 605.0, "dist": 8.0, "stream": "Southern Catchment Runoff Channel"},
    {"lat": 14.2320, "lon": 76.4080, "slope": 2.0, "elevation": 608.0, "dist": 28.0, "stream": "Vedavati Micro-Stream Trunk"},
    {"lat": 14.2380, "lon": 76.4020, "slope": 4.1, "elevation": 620.0, "dist": 5.0, "stream": "Eastern Secondary Stream"},
    {"lat": 14.2275, "lon": 76.4005, "slope": 3.1, "elevation": 618.0, "dist": 22.0, "stream": "Vedavati Micro-Stream Trunk"},
    {"lat": 14.2340, "lon": 76.3900, "slope": 7.8, "elevation": 645.0, "dist": 75.0, "stream": "Northern Gully Tributary"},
    {"lat": 14.2328, "lon": 76.4031, "slope": 2.9, "elevation": 601.0, "dist": 14.0, "stream": "Eastern Secondary Stream"},
    {"lat": 14.2220, "lon": 76.3920, "slope": 2.2, "elevation": 609.0, "dist": 9.0, "stream": "Vedavati Micro-Stream Trunk"},
]

MOCK_RIDGE_POINTS = [
    {"lat": 14.2450, "lon": 76.3750, "slope": 34.2, "elevation": 892.0, "dist": 420.0, "ridge": "Chitradurga Granitic Ridge Crest"},
    {"lat": 14.2480, "lon": 76.3780, "slope": 29.5, "elevation": 840.0, "dist": 310.0, "ridge": "Rocky Cliff Escarpment"},
    {"lat": 14.2520, "lon": 76.3820, "slope": 32.8, "elevation": 870.0, "dist": 290.0, "ridge": "Northern Hillcrest Ridge"},
    {"lat": 14.2410, "lon": 76.3710, "slope": 38.0, "elevation": 915.0, "dist": 460.0, "ridge": "Knife-edge Mountain Divide"},
]


def _haversine_distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculates approximate distance in meters between two coordinates."""
    R = 6371000.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    a = math.sin(delta_phi / 2.0)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def evaluate_topography(
    latitude: float,
    longitude: float,
    asset_type: str = "Check Dam",
    max_slope_threshold: float = 15.0,
    max_distance_threshold_m: float = 100.0
) -> Dict[str, Any]:
    """
    Evaluates terrain suitability for a watershed intervention.

    Queries PostGIS if active; otherwise uses deterministic geospatial model.
    Returns:
    {
        "slope_degrees": float,
        "elevation_meters": float,
        "distance_to_drainage_m": float,
        "is_valid_drainage": bool,
        "slope_verdict": "PASS" | "WARN" | "FAIL",
        "drainage_verdict": "PASS" | "WARN" | "FAIL",
        "reasoning": str
    }
    """
    # 1. ATTEMPT REAL POSTGIS SPATIAL QUERY
    if not USE_MOCK_POSTGIS and is_postgis_available():
        try:
            conn = get_db_connection()
            with conn.cursor() as cur:
                # Query nearest DEM zone
                cur.execute("""
                    SELECT elevation_meters, slope_degrees, zone_name
                    FROM dem_zones
                    ORDER BY geom <-> ST_SetSRID(ST_MakePoint(%s, %s), 4326)
                    LIMIT 1;
                """, (longitude, latitude))
                dem_row = cur.fetchone()

                # Query distance to nearest natural drainage line in meters
                cur.execute("""
                    SELECT 
                        ST_Distance(geom::geography, ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography) AS dist_m,
                        stream_name
                    FROM drainage_lines
                    ORDER BY geom <-> ST_SetSRID(ST_MakePoint(%s, %s), 4326)
                    LIMIT 1;
                """, (longitude, latitude, longitude, latitude))
                drain_row = cur.fetchone()

            conn.close()

            if dem_row and drain_row:
                elevation = float(dem_row[0])
                slope = float(dem_row[1])
                dist_m = float(drain_row[0])
                stream_name = drain_row[1]

                is_valid = (slope <= max_slope_threshold) and (dist_m <= max_distance_threshold_m)
                slope_verdict = "PASS" if slope <= 8.0 else ("WARN" if slope <= max_slope_threshold else "FAIL")
                drain_verdict = "PASS" if dist_m <= 50.0 else ("WARN" if dist_m <= max_distance_threshold_m else "FAIL")

                if not is_valid:
                    reasoning = f"Severe anomaly: slope is {slope:.1f}° (> {max_slope_threshold}°) and distance to {stream_name} is {dist_m:.0f}m (> {max_distance_threshold_m}m). Unviable water harvesting site."
                else:
                    reasoning = f"Optimal topography: slope {slope:.1f}° sits {dist_m:.0f}m from {stream_name} in low-velocity catchment."

                return {
                    "slope_degrees": round(slope, 1),
                    "elevation_meters": round(elevation, 1),
                    "distance_to_drainage_m": round(dist_m, 1),
                    "is_valid_drainage": is_valid,
                    "slope_verdict": slope_verdict,
                    "drainage_verdict": drain_verdict,
                    "reasoning": reasoning
                }
        except Exception as e:
            print(f"[Topo Agent Warning] PostGIS query failed ({e}). Reverting to mock spatial model.")

    # 2. DETERMINISTIC GEOSPATIAL FALLBACK MODEL
    # Find closest known watershed anchor
    all_points = MOCK_VALLEY_POINTS + MOCK_RIDGE_POINTS
    closest = min(all_points, key=lambda p: _haversine_distance_m(latitude, longitude, p["lat"], p["lon"]))
    dist_to_anchor = _haversine_distance_m(latitude, longitude, closest["lat"], closest["lon"])

    if "ridge" in closest or closest.get("slope", 0) > 20:
        # Steep ridge profile
        slope = closest.get("slope", 32.5)
        elevation = closest.get("elevation", 880.0)
        dist_m = closest.get("dist", 380.0)
        is_valid = False
        slope_verdict = "FAIL"
        drain_verdict = "FAIL"
        reasoning = f"CRITICAL CONTRADICTION: DEM records {slope:.1f}° steep mountain ridge crest ({dist_m:.0f}m to nearest stream). Zero catchment basin exists."
    elif dist_to_anchor > 1000 and (latitude > 14.24 or longitude < 76.38):
        # Far hill crest
        slope = 28.4
        elevation = 820.0
        dist_m = 320.0
        is_valid = False
        slope_verdict = "FAIL"
        drain_verdict = "FAIL"
        reasoning = f"Steep hillside terrain ({slope:.1f}°) isolated from drainage channel ({dist_m:.0f}m). Unviable for {asset_type}."
    else:
        # Valley floor
        slope = closest.get("slope", 2.8)
        elevation = closest.get("elevation", 610.0)
        dist_m = closest.get("dist", 18.0)
        is_valid = True
        slope_verdict = "PASS" if slope <= 8.0 else "WARN"
        drain_verdict = "PASS" if dist_m <= 50.0 else "WARN"
        stream_name = closest.get("stream", "Valley Thalweg Drainage")
        reasoning = f"Slope is {slope:.1f}° with {dist_m:.0f}m offset to {stream_name}. Ideal water harvesting catchment."

    return {
        "slope_degrees": round(slope, 1),
        "elevation_meters": round(elevation, 1),
        "distance_to_drainage_m": round(dist_m, 1),
        "is_valid_drainage": is_valid,
        "slope_verdict": slope_verdict,
        "drainage_verdict": drain_verdict,
        "reasoning": reasoning
    }


if __name__ == "__main__":
    print("Testing Topo Agent:")
    valley_res = evaluate_topography(14.2262, 76.3982, "Check Dam")
    print("Valley Point:", valley_res)
    ridge_res = evaluate_topography(14.2450, 76.3750, "Check Dam")
    print("Ridge Point:", ridge_res)
