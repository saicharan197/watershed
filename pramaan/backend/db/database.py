"""
backend/db/database.py
----------------------
Database connection helper and PostGIS integration.
Provides connection pooling for PostgreSQL + PostGIS with graceful fallback
to high-fidelity mock storage when Docker PostGIS is offline or USE_MOCK_POSTGIS=True.
"""

import os
import json
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv

load_dotenv()

USE_MOCK_POSTGIS = os.getenv("USE_MOCK_POSTGIS", "true").lower() in ("true", "1", "yes")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/watershed_db")

# Flag for real psycopg2 availability
PSYCOPG2_AVAILABLE = False
try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    PSYCOPG2_AVAILABLE = True
except ImportError:
    PSYCOPG2_AVAILABLE = False


def get_db_connection():
    """
    Returns a live psycopg2 connection to PostgreSQL/PostGIS.
    Raises ConnectionError if connection fails.
    """
    if not PSYCOPG2_AVAILABLE:
        raise ConnectionError("psycopg2 is not installed.")
    
    # Try connecting with short timeout
    return psycopg2.connect(DATABASE_URL, connect_timeout=3)


def is_postgis_available() -> bool:
    """Checks whether live PostGIS database is reachable and initialized."""
    if USE_MOCK_POSTGIS or not PSYCOPG2_AVAILABLE:
        return False
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT PostGIS_Version();")
            version = cur.fetchone()
        conn.close()
        return bool(version)
    except Exception:
        return False


# In-memory store for newly evaluated interventions if PostGIS is offline
_IN_MEMORY_INTERVENTIONS: Dict[str, Dict[str, Any]] = {}


def save_intervention(intervention_data: Dict[str, Any]) -> bool:
    """
    Saves an evaluated intervention to PostGIS or in-memory fallback.
    """
    int_id = intervention_data["id"]
    _IN_MEMORY_INTERVENTIONS[int_id] = intervention_data

    if is_postgis_available():
        try:
            conn = get_db_connection()
            with conn.cursor() as cur:
                query = """
                INSERT INTO interventions (
                    id, asset_type, latitude, longitude, date_built, status,
                    image_url, confidence_score, status_color, recommended_action,
                    agent_debate_log, ecological_time_series, geom
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326))
                ON CONFLICT (id) DO UPDATE SET
                    confidence_score = EXCLUDED.confidence_score,
                    status_color = EXCLUDED.status_color,
                    recommended_action = EXCLUDED.recommended_action,
                    agent_debate_log = EXCLUDED.agent_debate_log,
                    ecological_time_series = EXCLUDED.ecological_time_series;
                """
                cur.execute(
                    query,
                    (
                        int_id,
                        intervention_data.get("asset_type", "Check Dam"),
                        intervention_data["latitude"],
                        intervention_data["longitude"],
                        intervention_data.get("date_built", "2023-01-15"),
                        intervention_data.get("status", "Evaluated"),
                        intervention_data.get("image_url", ""),
                        intervention_data.get("final_confidence_score", 0),
                        intervention_data.get("status_color", "YELLOW"),
                        intervention_data.get("recommended_action", "Desk Review"),
                        json.dumps(intervention_data.get("agent_debate_log", [])),
                        json.dumps(intervention_data.get("ecological_time_series", [])),
                        intervention_data["longitude"],
                        intervention_data["latitude"],
                    ),
                )
                conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"[Database Warning] Failed to write to PostGIS: {e}. Saved in-memory.")
            return False
    return True


def get_all_interventions() -> List[Dict[str, Any]]:
    """
    Retrieves all interventions from PostGIS if available, otherwise in-memory.
    """
    if is_postgis_available():
        try:
            conn = get_db_connection()
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM interventions ORDER BY created_at DESC;")
                records = cur.fetchall()
            conn.close()
            return [dict(r) for r in records]
        except Exception as e:
            print(f"[Database Warning] Failed to query PostGIS: {e}")
    
    return list(_IN_MEMORY_INTERVENTIONS.values())
