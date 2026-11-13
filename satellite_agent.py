#!/usr/bin/env python3
"""
satellite_agent.py
------------------
Autonomous Earth Engine agent for satellite-based watershed monitoring.

Capabilities:
1. Connects to Google Earth Engine (GEE) with automatic authentication handling.
2. Accepts Latitude, Longitude, and a target Intervention Date.
3. Buffers the point by 100 meters (Area of Interest / ROI).
4. Queries Sentinel-2 Surface Reflectance (harmonized) with cloud masking:
   - Calculates median NDWI (Normalized Difference Water Index: Green - NIR)
   - Calculates median NDVI (Normalized Difference Vegetation Index: NIR - RED)
   - Evaluates a 30-day window BEFORE the date and a 30-day window AFTER the date.
5. Implements Sentinel-1 SAR (C-band synthetic aperture radar) as an automatic fallback:
   - If Sentinel-2 optical data is unavailable (e.g. cloudy during monsoon or 0 scenes),
     Sentinel-1 GRD IW backscatter (VV band) is queried to assess surface water specular reflection.
6. Returns a structured JSON dictionary detailing before/after metrics and detected changes.
7. Includes test execution with sample watershed coordinates.
"""

import os
import sys
import json
import argparse
from datetime import datetime, timedelta
from pathlib import Path

from dotenv import load_dotenv
import ee

# Load environment variables from .env file (e.g., EE_PROJECT_ID or GOOGLE_CLOUD_PROJECT)
load_dotenv()


# ==============================================================================
# 1. GOOGLE EARTH ENGINE INITIALIZATION & AUTHENTICATION
# ==============================================================================
def initialize_earth_engine(project: str | None = None) -> None:
    """
    Initializes Google Earth Engine.
    Attempts silent initialization using saved persistent credentials or specified project.
    If unauthenticated or credentials expired, prompts authentication flow.
    """
    # Resolve GCP project ID if not explicitly passed
    if not project:
        project = (
            os.getenv("EE_PROJECT_ID")
            or os.getenv("GEE_PROJECT")
            or os.getenv("GOOGLE_CLOUD_PROJECT")
        )

    init_kwargs = {"project": project} if project else {}

    try:
        ee.Initialize(**init_kwargs)
        project_str = f" with project '{project}'" if project else ""
        print(f"[GEE] Earth Engine initialized successfully{project_str}.")
    except Exception as e:
        print(f"[GEE] Standard initialization failed ({e}).")
        print("[GEE] Attempting ee.Authenticate() to establish new credentials...")
        try:
            ee.Authenticate()
            ee.Initialize(**init_kwargs)
            print("[GEE] Earth Engine authenticated and initialized successfully.")
        except Exception as auth_err:
            raise RuntimeError(
                f"\n[GEE ERROR] Failed to authenticate/initialize Google Earth Engine: {auth_err}\n"
                "Please verify that:\n"
                "  1. You have registered an Earth Engine cloud project: https://code.earthengine.google.com/\n"
                "  2. You provide a valid project ID via EE_PROJECT_ID in .env or --project argument.\n"
                "  3. You have an active internet connection to contact Google OAuth servers.\n"
            ) from auth_err


# ==============================================================================
# 2. SENTINEL-2 OPTICAL ANALYSIS (NDWI & NDVI)
# ==============================================================================
def mask_s2_clouds(image: ee.Image) -> ee.Image:
    """
    Masks clouds and cirrus using Sentinel-2 Scene Classification Layer (SCL).
    SCL Classes masked:
      3  = Cloud shadow
      8  = Cloud medium probability
      9  = Cloud high probability
      10 = Thin cirrus
    """
    scl = image.select("SCL")
    valid_mask = (
        scl.neq(3)
        .And(scl.neq(8))
        .And(scl.neq(9))
        .And(scl.neq(10))
    )
    return image.updateMask(valid_mask)


def compute_optical_indices(image: ee.Image) -> ee.Image:
    """
    Computes NDWI (McFeeters 1996) and NDVI for Sentinel-2:
      NDWI = (Green - NIR) / (Green + NIR) -> (B3 - B8) / (B3 + B8)
      NDVI = (NIR - Red) / (NIR + Red)     -> (B8 - B4) / (B8 + B4)
    """
    ndwi = image.normalizedDifference(["B3", "B8"]).rename("NDWI")
    ndvi = image.normalizedDifference(["B8", "B4"]).rename("NDVI")
    return image.addBands([ndwi, ndvi])


def query_sentinel2_indices(
    roi: ee.Geometry,
    start_date: str,
    end_date: str
) -> dict | None:
    """
    Queries Sentinel-2 Level-2A (harmonized) over the ROI for the specified date window.
    Returns median NDWI and NDVI if valid optical data is present; otherwise returns None.
    """
    try:
        s2_collection = (
            ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
            .filterBounds(roi)
            .filterDate(start_date, end_date)
            .map(mask_s2_clouds)
            .map(compute_optical_indices)
        )

        scenes_count = s2_collection.size().getInfo()
        if scenes_count == 0:
            return None

        # Create median composite across the 30-day window
        composite = s2_collection.select(["NDWI", "NDVI"]).median()

        # Reduce median across the 100m buffer
        stats = composite.reduceRegion(
            reducer=ee.Reducer.median(),
            geometry=roi,
            scale=10,
            maxPixels=1e8
        ).getInfo()

        ndwi = stats.get("NDWI")
        ndvi = stats.get("NDVI")

        # If all pixels inside the 100m buffer were masked by cloud coverage
        if ndwi is None and ndvi is None:
            return None

        return {
            "sensor": "Sentinel-2 (Optical MSI)",
            "scenes_found": scenes_count,
            "ndwi_median": round(ndwi, 4) if ndwi is not None else None,
            "ndvi_median": round(ndvi, 4) if ndvi is not None else None,
            "cloud_coverage_issue": False
        }

    except Exception as e:
        print(f"[Warning] Sentinel-2 query error ({e}). Falling back to SAR...")
        return None


# ==============================================================================
# 3. SENTINEL-1 SAR FALLBACK (RADAR SURFACE WATER PROXY)
# ==============================================================================
def query_sentinel1_sar_fallback(
    roi: ee.Geometry,
    start_date: str,
    end_date: str
) -> dict:
    """
    Fallback radar query using Sentinel-1 C-band synthetic aperture radar (SAR GRD).
    Calculates median VV backscatter in decibels (dB).
    Smooth open water exhibits specular reflection, yielding very low VV backscatter (< -15 dB).
    """
    try:
        s1_col = (
            ee.ImageCollection("COPERNICUS/S1_GRD")
            .filterBounds(roi)
            .filterDate(start_date, end_date)
            .filter(ee.Filter.eq("instrumentMode", "IW"))
            .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VV"))
        )

        scenes_count = s1_col.size().getInfo()
        if scenes_count == 0:
            return {
                "sensor": "None (No scenes available)",
                "scenes_found": 0,
                "ndwi_median": None,
                "ndvi_median": None,
                "sar_vv_db_median": None,
                "water_detected_proxy": None,
                "note": "No Sentinel-2 or Sentinel-1 scenes available in this time window."
            }

        # Calculate median composite for VV backscatter in dB
        median_vv = s1_col.select("VV").median()
        stats = median_vv.reduceRegion(
            reducer=ee.Reducer.median(),
            geometry=roi,
            scale=10,
            maxPixels=1e8
        ).getInfo()

        vv_db = stats.get("VV")
        # Surface water specular threshold: backscatter typically drops below -15 dB
        water_detected = (vv_db is not None and vv_db < -15.0)

        # Approximate water index proxy mapped to [-1, 1] range for compatibility
        # Mapping -25 dB (clear water) to +0.8, -5 dB (dry rough soil) to -0.6
        approx_ndwi = None
        if vv_db is not None:
            clamped_vv = max(-25.0, min(-5.0, vv_db))
            approx_ndwi = round(-0.07 * clamped_vv - 0.95, 4)

        return {
            "sensor": "Sentinel-1 (SAR Fallback)",
            "scenes_found": scenes_count,
            "ndwi_median": approx_ndwi,  # Radar water index proxy
            "ndvi_median": None,         # Optical vegetation index cannot be measured via SAR
            "sar_vv_db_median": round(vv_db, 2) if vv_db is not None else None,
            "sar_water_detected": water_detected,
            "note": "Sentinel-2 optical was cloudy/unavailable. Derived water proxy from Sentinel-1 VV backscatter."
        }

    except Exception as e:
        return {
            "sensor": "Error",
            "scenes_found": 0,
            "ndwi_median": None,
            "ndvi_median": None,
            "error": str(e)
        }


# ==============================================================================
# 4. MAIN AGENT ANALYSIS FUNCTION
# ==============================================================================
def analyze_watershed_point(
    latitude: float,
    longitude: float,
    date_str: str,
    buffer_meters: float = 100.0,
    project: str | None = None
) -> dict:
    """
    Main agent function to monitor watershed intervention.
    
    Parameters:
      latitude: Latitude in decimal degrees
      longitude: Longitude in decimal degrees
      date_str: Date string formatted as 'YYYY-MM-DD'
      buffer_meters: Radius of the buffer around the point (default 100m)
      project: Google Cloud Earth Engine Project ID (optional)
      
    Returns:
      JSON-serializable dictionary with before/after analysis.
    """
    # 1. Initialize GEE
    initialize_earth_engine(project=project)

    # 2. Parse dates and 30-day temporal windows
    target_dt = datetime.strptime(date_str, "%Y-%m-%d")
    before_start_dt = target_dt - timedelta(days=30)
    after_end_dt = target_dt + timedelta(days=30)

    date_before_start = before_start_dt.strftime("%Y-%m-%d")
    date_target = target_dt.strftime("%Y-%m-%d")
    date_after_end = after_end_dt.strftime("%Y-%m-%d")

    # 3. Create 100-meter buffer region of interest (ROI)
    point = ee.Geometry.Point([longitude, latitude])
    roi = point.buffer(buffer_meters)

    # 4. Evaluate BEFORE window (30 days before target date)
    print(f"[Satellite Agent] Querying 30 days BEFORE ({date_before_start} to {date_target})...")
    before_data = query_sentinel2_indices(roi, date_before_start, date_target)
    if before_data is None:
        print("[Satellite Agent] Sentinel-2 unavailable/cloudy. Activating Sentinel-1 SAR fallback...")
        before_data = query_sentinel1_sar_fallback(roi, date_before_start, date_target)
    before_data["window"] = f"{date_before_start} to {date_target}"

    # 5. Evaluate AFTER window (30 days after target date)
    print(f"[Satellite Agent] Querying 30 days AFTER ({date_target} to {date_after_end})...")
    after_data = query_sentinel2_indices(roi, date_target, date_after_end)
    if after_data is None:
        print("[Satellite Agent] Sentinel-2 unavailable/cloudy. Activating Sentinel-1 SAR fallback...")
        after_data = query_sentinel1_sar_fallback(roi, date_target, date_after_end)
    after_data["window"] = f"{date_target} to {date_after_end}"

    # 6. Compute Delta changes & generate hydrological interpretation
    delta_ndwi = None
    delta_ndvi = None
    water_increased = None
    vegetation_increased = None

    if before_data.get("ndwi_median") is not None and after_data.get("ndwi_median") is not None:
        delta_ndwi = round(after_data["ndwi_median"] - before_data["ndwi_median"], 4)
        water_increased = delta_ndwi > 0.05

    if before_data.get("ndvi_median") is not None and after_data.get("ndvi_median") is not None:
        delta_ndvi = round(after_data["ndvi_median"] - before_data["ndvi_median"], 4)
        vegetation_increased = delta_ndvi > 0.05

    # Synthesize interpretation
    interpretation_parts = []
    if delta_ndwi is not None:
        if delta_ndwi >= 0.1:
            interpretation_parts.append(f"Significant water accumulation detected (ΔNDWI: +{delta_ndwi}).")
        elif delta_ndwi <= -0.1:
            interpretation_parts.append(f"Water surface drying/loss observed (ΔNDWI: {delta_ndwi}).")
        else:
            interpretation_parts.append(f"Stable water presence (ΔNDWI: {delta_ndwi:+0.4f}).")

    if delta_ndvi is not None:
        if delta_ndvi >= 0.08:
            interpretation_parts.append(f"Notable vegetation/canopy greening detected (ΔNDVI: +{delta_ndvi}).")
        elif delta_ndvi <= -0.08:
            interpretation_parts.append(f"Vegetation reduction/clearing observed (ΔNDVI: {delta_ndvi}).")

    if not interpretation_parts:
        interpretation_parts.append("Optical indices limited; refer to radar SAR backscatter metrics.")

    # 7. Construct final JSON response dictionary
    result = {
        "status": "success",
        "query": {
            "latitude": latitude,
            "longitude": longitude,
            "date": date_str,
            "buffer_radius_m": buffer_meters,
            "evaluation_period_days": 30
        },
        "before_intervention": before_data,
        "after_intervention": after_data,
        "impact_assessment": {
            "delta_ndwi": delta_ndwi,
            "delta_ndvi": delta_ndvi,
            "water_retention_increased": water_increased,
            "vegetation_increased": vegetation_increased,
            "summary": " ".join(interpretation_parts)
        }
    }

    return result


# ==============================================================================
# 5. COMMAND LINE INTERFACE & TEST EXECUTION
# ==============================================================================
def main():
    parser = argparse.ArgumentParser(
        description="Autonomous Earth Engine Agent for Watershed Monitoring."
    )
    parser.add_argument("--lat", type=float, default=17.55120, help="Latitude (default: 17.55120)")
    parser.add_argument("--lon", type=float, default=73.85240, help="Longitude (default: 73.85240)")
    parser.add_argument("--date", type=str, default="2023-01-15", help="Target intervention date YYYY-MM-DD (default: 2023-01-15)")
    parser.add_argument("--buffer", type=float, default=100.0, help="Buffer radius in meters (default: 100.0)")
    parser.add_argument("--project", type=str, default=None, help="Google Cloud / Earth Engine Project ID")

    args = parser.parse_args()

    print("==================================================")
    print("      SATELLITE WATERSHED MONITORING AGENT       ")
    print("==================================================")
    print(f"Target Location: Lat {args.lat:.5f}, Lon {args.lon:.5f}")
    print(f"Intervention Date: {args.date} (Evaluating ±30 days)")
    print(f"Buffer Area: {args.buffer} meters")
    print("--------------------------------------------------\n")

    try:
        report = analyze_watershed_point(
            latitude=args.lat,
            longitude=args.lon,
            date_str=args.date,
            buffer_meters=args.buffer,
            project=args.project
        )
        print("\n================ FINAL JSON OUTPUT ================")
        print(json.dumps(report, indent=4))
        print("====================================================")
    except Exception as e:
        print(f"\n[Execution Halted] {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

