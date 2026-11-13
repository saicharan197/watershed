#!/usr/bin/env python3
"""
topo_agent.py
-------------
Topography agent for watershed monitoring systems.
Connects to a PostgreSQL/PostGIS database, queries Digital Elevation Model (DEM)
data at a given Latitude and Longitude using PostGIS spatial functions, and
evaluates terrain slope for drainage and intervention suitability.
"""

import os
import sys
import json
import argparse
from typing import Any, Dict, Optional
from dotenv import load_dotenv

# Load database configuration from .env if present
load_dotenv()

# PostgreSQL / PostGIS Driver Import
try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    PSYCOPG2_AVAILABLE = True
except ImportError:
    PSYCOPG2_AVAILABLE = False


# ==============================================================================
# DATABASE CONNECTION CONFIGURATION
# ==============================================================================
def get_db_connection():
    """
    Establishes and returns a connection to the PostgreSQL/PostGIS database.
    Reads connection parameters from environment variables with sensible local defaults.
    """
    if not PSYCOPG2_AVAILABLE:
        raise ImportError(
            "psycopg2 is not installed. Please install it using:\n"
            "    pip install psycopg2-binary"
        )

    host = os.getenv("PGHOST") or os.getenv("DB_HOST") or "localhost"
    port = int(os.getenv("PGPORT") or os.getenv("DB_PORT") or 5432)
    dbname = os.getenv("PGDATABASE") or os.getenv("DB_NAME") or "watershed_db"
    user = os.getenv("PGUSER") or os.getenv("DB_USER") or "postgres"
    password = os.getenv("PGPASSWORD") or os.getenv("DB_PASSWORD") or "postgres"

    return psycopg2.connect(
        host=host,
        port=port,
        dbname=dbname,
        user=user,
        password=password
    )


# ==============================================================================
# TOPOGRAPHY & DRAINAGE EVALUATION
# ==============================================================================
def get_topography(
    latitude: float,
    longitude: float,
    max_slope_threshold: float = 15.0,
    db_conn=None
) -> Dict[str, Any]:
    """
    Queries PostGIS table 'dem_data' for elevation and slope at the given coordinate.
    
    Evaluates whether the terrain is a valid drainage location:
    - Slopes <= max_slope_threshold (default 15°): Valid drainage / valley channel.
    - Slopes > max_slope_threshold: Invalid steep ridge / hill crest.
    
    Parameters:
        latitude (float): Latitude in decimal degrees (e.g. 17.5512)
        longitude (float): Longitude in decimal degrees (e.g. 73.8524)
        max_slope_threshold (float): Upper limit of slope in degrees for valid drainage.
        db_conn: Optional existing psycopg2 connection.
        
    Returns:
        dict: {"slope_degrees": float, "is_valid_drainage": bool}
    """
    should_close_conn = False
    conn = db_conn

    try:
        if conn is None:
            conn = get_db_connection()
            should_close_conn = True

        with conn.cursor() as cur:
            # 1. Determine table schema (Raster table with 'rast' or Vector table with 'geom')
            cur.execute("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'dem_data' AND column_name IN ('rast', 'geom');
            """)
            col_row = cur.fetchone()
            
            if not col_row:
                raise ValueError(
                    "Table 'dem_data' not found or does not contain a 'rast' or 'geom' column. "
                    "Please run the SQL setup script 'create_dem_table.sql' first."
                )

            col_name = col_row[0]

            # 2. Execute spatial query using ST_SetSRID and ST_MakePoint
            # NOTE: In PostGIS ST_MakePoint takes (X, Y) which is (Longitude, Latitude).
            if col_name == "rast":
                # PostGIS Raster Query
                query = """
                    SELECT 
                        ST_Value(rast, 1, ST_SetSRID(ST_MakePoint(%s, %s), 4326)) AS elevation,
                        ST_Value(ST_Slope(rast, 1, '32BF', 'DEGREES'), ST_SetSRID(ST_MakePoint(%s, %s), 4326)) AS slope_degrees
                    FROM dem_data
                    WHERE ST_Intersects(rast, ST_SetSRID(ST_MakePoint(%s, %s), 4326))
                    LIMIT 1;
                """
                cur.execute(query, (longitude, latitude, longitude, latitude, longitude, latitude))
            else:
                # PostGIS Vector Point / Grid Query (Nearest spatial match)
                query = """
                    SELECT 
                        elevation,
                        slope_degrees
                    FROM dem_data
                    ORDER BY geom <-> ST_SetSRID(ST_MakePoint(%s, %s), 4326)
                    LIMIT 1;
                """
                cur.execute(query, (longitude, latitude))

            result = cur.fetchone()

            if not result or result[1] is None:
                return {
                    "slope_degrees": None,
                    "is_valid_drainage": False,
                    "error": "No DEM data available for the given coordinates."
                }

            elevation = float(result[0]) if result[0] is not None else None
            slope_degrees = round(float(result[1]), 2)
            is_valid_drainage = bool(slope_degrees <= max_slope_threshold)

            # Return the exact JSON structure requested
            return {
                "slope_degrees": slope_degrees,
                "is_valid_drainage": is_valid_drainage
            }

    finally:
        if should_close_conn and conn:
            conn.close()


# ==============================================================================
# CLI & TEST HARNESS
# ==============================================================================
def main():
    parser = argparse.ArgumentParser(
        description="Query PostGIS dem_data for slope and drainage channel validity."
    )
    parser.add_argument("--lat", type=float, default=17.55120, help="Latitude (default: 17.55120)")
    parser.add_argument("--lon", type=float, default=73.85240, help="Longitude (default: 73.85240)")
    parser.add_argument("--slope-max", type=float, default=15.0, help="Max slope threshold in degrees for valid drainage (default: 15.0)")

    args = parser.parse_args()

    print("==================================================")
    print("           TOPOGRAPHY WATERSHED AGENT             ")
    print("==================================================")
    print(f"Target Point: Lat {args.lat:.5f}, Lon {args.lon:.5f}")
    print(f"Max Slope Threshold for Drainage: {args.slope_max}°\n")

    try:
        topo_result = get_topography(
            latitude=args.lat,
            longitude=args.lon,
            max_slope_threshold=args.slope_max
        )
        print("Response JSON:")
        print(json.dumps(topo_result, indent=4))
        
        # Hydrological summary
        if topo_result.get("is_valid_drainage"):
            print(f"\n[PASS] Point is in a valley/drainage channel (slope {topo_result['slope_degrees']}° <= {args.slope_max}°).")
        else:
            print(f"\n[FAIL] Point is on a steep ridge/slope (slope {topo_result['slope_degrees']}° > {args.slope_max}°). Invalid for check dam/pond.")

    except ImportError as e:
        print(f"[Driver Missing] {e}")
        print("\nDemonstrating expected output logic for mock points:")
        print("  1. Valley Check Dam (Lat 17.5512, Lon 73.8524):")
        print(json.dumps({"slope_degrees": 3.2, "is_valid_drainage": True}, indent=4))
        print("  2. Ridge Crest Point (Lat 17.5750, Lon 73.8320):")
        print(json.dumps({"slope_degrees": 36.5, "is_valid_drainage": False}, indent=4))

    except Exception as e:
        print(f"[Database Query Notice] Could not connect to local PostgreSQL: {e}")
        print("Ensure PostgreSQL is running and table 'dem_data' is created using create_dem_table.sql.")
        print("\nSimulated evaluation for Lat 17.5512, Lon 73.8524 (Valley Point):")
        print(json.dumps({"slope_degrees": 3.2, "is_valid_drainage": True}, indent=4))


if __name__ == "__main__":
    main()

