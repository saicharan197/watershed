#!/usr/bin/env python3
"""
backend/data/seed_mock_data.py
------------------------------
Generates mock_bhuvan_data.csv containing 15 realistic Karnataka watershed cases
for Smart India Hackathon (SIH 2026) Problem Statement SIH26015 (WDC-PMKSY 2.0).

Scenarios covered:
1. Valid valley check dams, farm ponds, percolation tanks (GREEN, Auto-Verified)
2. Ridge-spoofed check dams (RED, GPS Spoofing Fraud on >30° mountain ridges)
3. Monsoon puddle fraud (RED, Temporary rainfall puddles claimed as check dams)
4. Dry dam / failed siltation (YELLOW/RED, Structure built but zero retention)
5. Cloud-obscured farm ponds (YELLOW, Cloud cover requires Sentinel-1 SAR fallback)
"""

import os
import csv
import json
from pathlib import Path
from typing import List, Dict, Any

DATA_DIR = Path(__file__).resolve().parent
CSV_PATH = DATA_DIR / "mock_bhuvan_data.csv"

# 15 Realistic Karnataka Watershed Interventions (Chitradurga, Tumakuru, Kolar, Ballari clusters)
KARNATAKA_WATERSHED_CASES = [
    # --- 1. VALID VALLEY FLOOR CHECK DAM ---
    {
        "intervention_id": "BHU-KA-001",
        "asset_type": "Check Dam",
        "latitude": 14.2262,
        "longitude": 76.3982,
        "date_built": "2023-01-15",
        "status": "Completed",
        "claimed_cost_lakhs": 4.5,
        "image_url": "https://images.unsplash.com/photo-1578328819058-b69f3a3b0f6b?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "Valley Floor Stream Bed",
        "slope_degrees": 2.4,
        "dist_to_drainage_m": 12.0,
        "optical_cloud_cover_pct": 8.0,
        "ndwi_delta": 0.42,
        "status_color": "GREEN",
        "final_confidence_score": 96,
        "recommended_action": "Approve Funds",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "PASS", "message": "High-resolution photo detects reinforced masonry check dam with active upstream impoundment (Confidence: 94%)."},
            {"agent": "Topo Agent", "verdict": "PASS", "message": "PostGIS query validates 2.4° slope, located directly in 3rd-order natural drainage thalweg (12m offset)."},
            {"agent": "Satellite Agent", "verdict": "PASS", "message": "Sentinel-2 30-day median NDWI surged from -0.18 to +0.24 (+0.42 delta) post-construction in 100m buffer."},
            {"agent": "Climate Agent", "verdict": "PASS", "message": "Water retention sustained for 90 days after monsoon cessation, confirming authentic physical impoundment."},
            {"agent": "Chief Evaluator", "verdict": "APPROVED", "message": "Perfect cross-sensor convergence. Verified authentic check dam under WDC-PMKSY 2.0 guidelines."}
        ]
    },

    # --- 2. VALID FARM POND (AGRICULTURAL DEPRESSION) ---
    {
        "intervention_id": "BHU-KA-002",
        "asset_type": "Farm Pond",
        "latitude": 14.2302,
        "longitude": 76.4051,
        "date_built": "2023-02-10",
        "status": "Completed",
        "claimed_cost_lakhs": 2.2,
        "image_url": "https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "Lowland Agricultural Depression",
        "slope_degrees": 1.8,
        "dist_to_drainage_m": 35.0,
        "optical_cloud_cover_pct": 12.0,
        "ndwi_delta": 0.38,
        "status_color": "GREEN",
        "final_confidence_score": 92,
        "recommended_action": "Approve Funds",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "PASS", "message": "Earthen farm pond with compacted bund and plastic lining visible (Confidence: 91%)."},
            {"agent": "Topo Agent", "verdict": "PASS", "message": "Terrain slope 1.8° in alluvial agricultural basin. Excellent low-energy catchment basin."},
            {"agent": "Satellite Agent", "verdict": "PASS", "message": "Sentinel-2 NDWI indicates permanent standing water (+0.38 delta); localized NDVI increase of +0.15 around pond rim."},
            {"agent": "Climate Agent", "verdict": "PASS", "message": "Storage persists during post-monsoon dry season despite minimal 12mm monthly precipitation."},
            {"agent": "Chief Evaluator", "verdict": "APPROVED", "message": "Structural farm pond confirmed with measurable micro-irrigation ecological impact."}
        ]
    },

    # --- 3. RIDGE SPOOFING FRAUD (CLAIMED CHECK DAM ON 34° MOUNTAIN CREST) ---
    {
        "intervention_id": "BHU-KA-003",
        "asset_type": "Check Dam",
        "latitude": 14.2450,
        "longitude": 76.3750,
        "date_built": "2023-03-22",
        "status": "Completed",
        "claimed_cost_lakhs": 5.0,
        "image_url": "https://images.unsplash.com/photo-1542601906990-b4d3fb778b09?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "Rocky Quartzite Ridge Crest",
        "slope_degrees": 34.2,
        "dist_to_drainage_m": 420.0,
        "optical_cloud_cover_pct": 4.0,
        "ndwi_delta": -0.05,
        "status_color": "RED",
        "final_confidence_score": 14,
        "recommended_action": "Flag for Field Audit",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "PASS", "message": "Field photo depicts a concrete check dam structure with 88% confidence."},
            {"agent": "Topo Agent", "verdict": "FAIL", "message": "SEVERE CONTRADICTION: DEM reports 34.2° slope on a knife-edge ridge, 420m away from nearest stream bed. Water impoundment is physically impossible."},
            {"agent": "Satellite Agent", "verdict": "FAIL", "message": "Zero surface water signature detected. Sentinel-2 NDWI delta is -0.05 (bare exposed rock)."},
            {"agent": "Climate Agent", "verdict": "WARN", "message": "High-altitude runoff would immediately drain off steep scarp without any hydrological retention."},
            {"agent": "Chief Evaluator", "verdict": "REJECTED", "message": "CRITICAL GEOTAG SPOOFING FRAUD: Photo of a legitimate dam was uploaded with spoofed GPS coordinates on an unviable rocky mountain crest. Funds withheld."}
        ]
    },

    # --- 4. MONSOON PUDDLE FRAUD (TEMPORARY RAINWATER CLAIMED AS CHECK DAM) ---
    {
        "intervention_id": "BHU-KA-004",
        "asset_type": "Check Dam",
        "latitude": 14.2218,
        "longitude": 76.3918,
        "date_built": "2023-07-28",
        "status": "Completed",
        "claimed_cost_lakhs": 4.8,
        "image_url": "https://images.unsplash.com/photo-1516214104703-d870798883c5?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "Temporary Roadside Depression",
        "slope_degrees": 4.8,
        "dist_to_drainage_m": 185.0,
        "optical_cloud_cover_pct": 15.0,
        "ndwi_delta": 0.08,
        "status_color": "RED",
        "final_confidence_score": 26,
        "recommended_action": "Flag for Field Audit",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "WARN", "message": "Turbid water accumulation observed; no masonry, concrete, or stone-pitching structure visible in frame."},
            {"agent": "Topo Agent", "verdict": "WARN", "message": "Coordinate is an unchanneled roadside ditch 185m away from legitimate drainage corridors."},
            {"agent": "Satellite Agent", "verdict": "FAIL", "message": "Temporary moisture detected for 6 days only, vanishing completely in subsequent cloud-free passes."},
            {"agent": "Climate Agent", "verdict": "FAIL", "message": "CHIRPS reveals 142mm extreme monsoon cloudburst on July 26. Water was a transient monsoon puddle mislabeled as an infrastructure asset."},
            {"agent": "Chief Evaluator", "verdict": "REJECTED", "message": "PUDDLE FRAUD DETECTED: Ephemeral stormwater accumulation claimed as a permanent WDC-PMKSY civil structure. Denied."}
        ]
    },

    # --- 5. CLOUD-OBSCURED ASSET WITH SENTINEL-1 SAR FALLBACK ---
    {
        "intervention_id": "BHU-KA-005",
        "asset_type": "Farm Pond",
        "latitude": 14.2298,
        "longitude": 76.3942,
        "date_built": "2023-08-14",
        "status": "Under Construction",
        "claimed_cost_lakhs": 2.5,
        "image_url": "https://images.unsplash.com/photo-1590682680695-43b964a3ae17?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "Valley Farmland Catchment",
        "slope_degrees": 3.5,
        "dist_to_drainage_m": 45.0,
        "optical_cloud_cover_pct": 78.0,
        "ndwi_delta": 0.22,
        "status_color": "YELLOW",
        "final_confidence_score": 71,
        "recommended_action": "Flag for Desk Review",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "PASS", "message": "Field photo confirms newly excavated farm pond basin with earthen containment bund (Confidence: 82%)."},
            {"agent": "Topo Agent", "verdict": "PASS", "message": "Slope 3.5° inside natural gully depression. Suitable hydrological topography."},
            {"agent": "Satellite Agent", "verdict": "WARN", "message": "Persistent monsoon cloud cover (78%) invalidates Sentinel-2 optical bands. Activated Sentinel-1 C-band SAR: VV backscatter drop (-14.8 dB) indicates smooth specular reflection typical of standing water."},
            {"agent": "Climate Agent", "verdict": "PASS", "message": "Rainfall pattern consistent with normal regional monsoon; SAR water signal persists into low-rain week."},
            {"agent": "Chief Evaluator", "verdict": "REVIEW", "message": "SAR radar confirms standing water through clouds, but optical verification pending post-monsoon clearing. Flagged for desk sign-off."}
        ]
    },

    # --- 6. DRY DAM / FAILED SILTATION ASSET ---
    {
        "intervention_id": "BHU-KA-006",
        "asset_type": "Check Dam",
        "latitude": 14.2192,
        "longitude": 76.3972,
        "date_built": "2023-04-05",
        "status": "Completed",
        "claimed_cost_lakhs": 4.2,
        "image_url": "https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "Dry Tributary Bed",
        "slope_degrees": 2.1,
        "dist_to_drainage_m": 8.0,
        "optical_cloud_cover_pct": 5.0,
        "ndwi_delta": 0.02,
        "status_color": "YELLOW",
        "final_confidence_score": 58,
        "recommended_action": "Flag for Desk Review",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "PASS", "message": "Concrete check dam structure identified in dry streambed (Confidence: 85%)."},
            {"agent": "Topo Agent", "verdict": "PASS", "message": "Valid 2.1° slope directly intersecting natural drainage channel."},
            {"agent": "Satellite Agent", "verdict": "WARN", "message": "Negligible post-construction NDWI increase (+0.02). Optical imagery reveals severe siltation basin."},
            {"agent": "Climate Agent", "verdict": "FAIL", "message": "Region received 380mm monsoon rainfall, yet zero impoundment occurred due to porous sub-base or heavy siltation."},
            {"agent": "Chief Evaluator", "verdict": "REVIEW", "message": "Structure is physically built but hydrologically non-functional. Requires desiltation and engineering review before final milestone release."}
        ]
    },

    # --- 7. PERCOLATION TANK (VALID AQUIFER RECHARGE) ---
    {
        "intervention_id": "BHU-KA-007",
        "asset_type": "Percolation Tank",
        "latitude": 14.2320,
        "longitude": 76.4080,
        "date_built": "2022-11-18",
        "status": "Completed",
        "claimed_cost_lakhs": 6.8,
        "image_url": "https://images.unsplash.com/photo-1544620347-c4fd4a3d5957?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "Aquifer Recharge Foothill Flat",
        "slope_degrees": 2.0,
        "dist_to_drainage_m": 28.0,
        "optical_cloud_cover_pct": 9.0,
        "ndwi_delta": 0.31,
        "status_color": "GREEN",
        "final_confidence_score": 94,
        "recommended_action": "Approve Funds",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "PASS", "message": "Large excavated percolation tank with masonry surplus weir and stone pitching (Confidence: 95%)."},
            {"agent": "Topo Agent", "verdict": "PASS", "message": "Slope 2.0° located at foothill recharge zone. Optimal groundwater percolation siting."},
            {"agent": "Satellite Agent", "verdict": "PASS", "message": "Sentinel-2 shows cyclic water spread during monsoon and subsequent biomass greening (+0.28 NDVI delta in downstream zone)."},
            {"agent": "Climate Agent", "verdict": "PASS", "message": "Gradual infiltration rate correlates with permeable geological stratum as designed."},
            {"agent": "Chief Evaluator", "verdict": "APPROVED", "message": "High-value groundwater recharge asset successfully verified with demonstrable aquifer rejuvenation."}
        ]
    },

    # --- 8. RIDGE-SPOOFED FARM POND (ZERO CATCHMENT PEAK) ---
    {
        "intervention_id": "BHU-KA-008",
        "asset_type": "Farm Pond",
        "latitude": 14.2480,
        "longitude": 76.3780,
        "date_built": "2023-05-18",
        "status": "Completed",
        "claimed_cost_lakhs": 2.6,
        "image_url": "https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "Hilltop Scarp",
        "slope_degrees": 29.5,
        "dist_to_drainage_m": 310.0,
        "optical_cloud_cover_pct": 6.0,
        "ndwi_delta": -0.02,
        "status_color": "RED",
        "final_confidence_score": 18,
        "recommended_action": "Flag for Field Audit",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "PASS", "message": "Farm pond perimeter visible in submitted photograph (Confidence: 78%)."},
            {"agent": "Topo Agent", "verdict": "FAIL", "message": "Terrain slope 29.5° on granitic peak. Zero agricultural land exists within 1.5km buffer."},
            {"agent": "Satellite Agent", "verdict": "FAIL", "message": "Sentinel-2 and Sentinel-1 show continuous dry crystalline bedrock."},
            {"agent": "Climate Agent", "verdict": "FAIL", "message": "No drainage accumulation possible at mountain crest."},
            {"agent": "Chief Evaluator", "verdict": "REJECTED", "message": "Fraudulent claim using recycled imagery from another watershed. Immediate blacklisting recommended."}
        ]
    },

    # --- 9. GULLY PLUG (VALID HEADWATER CONSERVATION) ---
    {
        "intervention_id": "BHU-KA-009",
        "asset_type": "Gully Plug",
        "latitude": 14.2380,
        "longitude": 76.4020,
        "date_built": "2023-05-14",
        "status": "Completed",
        "claimed_cost_lakhs": 1.2,
        "image_url": "https://images.unsplash.com/photo-1542601906990-b4d3fb778b09?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "1st Order Gully Bed",
        "slope_degrees": 4.1,
        "dist_to_drainage_m": 5.0,
        "optical_cloud_cover_pct": 10.0,
        "ndwi_delta": 0.15,
        "status_color": "GREEN",
        "final_confidence_score": 89,
        "recommended_action": "Approve Funds",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "PASS", "message": "Loose boulder gully plug structure detected trapping upstream sediment (Confidence: 87%)."},
            {"agent": "Topo Agent", "verdict": "PASS", "message": "Slope 4.1° directly across 1st-order erosion gully thalweg."},
            {"agent": "Satellite Agent", "verdict": "PASS", "message": "Localized silt stabilization and post-monsoon vegetation retention detected (+0.12 NDVI delta)."},
            {"agent": "Climate Agent", "verdict": "PASS", "message": "Soil moisture moderation observed after peak intensity rainfall events."},
            {"agent": "Chief Evaluator", "verdict": "APPROVED", "message": "Effective soil and moisture conservation asset verified under ridge-to-valley treatment plan."}
        ]
    },

    # --- 10. AFFORESTATION RIPARIAN BUFFER ---
    {
        "intervention_id": "BHU-KA-010",
        "asset_type": "Afforestation",
        "latitude": 14.2275,
        "longitude": 76.4005,
        "date_built": "2022-10-12",
        "status": "Completed",
        "claimed_cost_lakhs": 3.8,
        "image_url": "https://images.unsplash.com/photo-1448375240586-882707db888b?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "Valley Stream Margin",
        "slope_degrees": 3.1,
        "dist_to_drainage_m": 22.0,
        "optical_cloud_cover_pct": 7.0,
        "ndwi_delta": 0.09,
        "status_color": "GREEN",
        "final_confidence_score": 93,
        "recommended_action": "Approve Funds",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "PASS", "message": "Sapling plantation with tree guards along stream embankment (Confidence: 91%)."},
            {"agent": "Topo Agent", "verdict": "PASS", "message": "Slope 3.1° along riparian flood terrace. Appropriate ecological buffer."},
            {"agent": "Satellite Agent", "verdict": "PASS", "message": "Sentinel-2 NDVI increased significantly over 12 months (+0.32), indicating established vegetative canopy."},
            {"agent": "Climate Agent", "verdict": "PASS", "message": "Vegetation index sustained through consecutive dry seasons, ruling out seasonal grass growth."},
            {"agent": "Chief Evaluator", "verdict": "APPROVED", "message": "Successful riparian afforestation verified with measurable long-term green cover gain."}
        ]
    },

    # --- 11. CONTOUR TRENCHING (UPSTREAM CATCHMENT) ---
    {
        "intervention_id": "BHU-KA-011",
        "asset_type": "Contour Trench",
        "latitude": 14.2340,
        "longitude": 76.3900,
        "date_built": "2023-06-15",
        "status": "Completed",
        "claimed_cost_lakhs": 2.1,
        "image_url": "https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "Mid-slope Hill Flank",
        "slope_degrees": 7.8,
        "dist_to_drainage_m": 75.0,
        "optical_cloud_cover_pct": 14.0,
        "ndwi_delta": 0.18,
        "status_color": "GREEN",
        "final_confidence_score": 88,
        "recommended_action": "Approve Funds",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "PASS", "message": "Continuous staggered contour trenches cut along topographic contour line (Confidence: 89%)."},
            {"agent": "Topo Agent", "verdict": "PASS", "message": "Slope 7.8° on upper catchment flank. Ideal slope for runoff deceleration."},
            {"agent": "Satellite Agent", "verdict": "PASS", "message": "Soil moisture bands show enhanced inter-trench retention and reduced erosion runoff."},
            {"agent": "Climate Agent", "verdict": "PASS", "message": "High rainfall runoff effectively trapped without breakages."},
            {"agent": "Chief Evaluator", "verdict": "APPROVED", "message": "Sound contour trench implementation protecting downstream valley infrastructure."}
        ]
    },

    # --- 12. MISREPRESENTED DRY LAND AS FARM POND ---
    {
        "intervention_id": "BHU-KA-012",
        "asset_type": "Farm Pond",
        "latitude": 14.2520,
        "longitude": 76.3820,
        "date_built": "2023-11-02",
        "status": "Completed",
        "claimed_cost_lakhs": 2.4,
        "image_url": "https://images.unsplash.com/photo-1509316975850-ff9c5deb0cd9?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "Degraded Ridge Slope",
        "slope_degrees": 32.8,
        "dist_to_drainage_m": 290.0,
        "optical_cloud_cover_pct": 5.0,
        "ndwi_delta": -0.06,
        "status_color": "RED",
        "final_confidence_score": 11,
        "recommended_action": "Flag for Field Audit",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "FAIL", "message": "Arid barren land with scrub; no excavation or pond bunding visible (Confidence: 92% negative)."},
            {"agent": "Topo Agent", "verdict": "FAIL", "message": "32.8° mountain slope unsuitable for water pond excavation."},
            {"agent": "Satellite Agent", "verdict": "FAIL", "message": "No NDWI delta. Constant high dry soil reflectance."},
            {"agent": "Climate Agent", "verdict": "FAIL", "message": "No hydrological response to 220mm seasonal rains."},
            {"agent": "Chief Evaluator", "verdict": "REJECTED", "message": "GHOST ASSET: Zero physical intervention on site. Flagged for strict disciplinary and recovery action."}
        ]
    },

    # --- 13. UNDER-CONSTRUCTION CHECK DAM (EARLY AUDIT) ---
    {
        "intervention_id": "BHU-KA-013",
        "asset_type": "Check Dam",
        "latitude": 14.2328,
        "longitude": 76.4031,
        "date_built": "2024-01-10",
        "status": "Under Construction",
        "claimed_cost_lakhs": 3.9,
        "image_url": "https://images.unsplash.com/photo-1541888946425-d0fbb186c5f7?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "Valley Alluvial Channel",
        "slope_degrees": 2.9,
        "dist_to_drainage_m": 14.0,
        "optical_cloud_cover_pct": 11.0,
        "ndwi_delta": 0.08,
        "status_color": "YELLOW",
        "final_confidence_score": 64,
        "recommended_action": "Flag for Desk Review",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "WARN", "message": "Foundation footing and steel rebar visible; masonry superstructure incomplete (Confidence: 75%)."},
            {"agent": "Topo Agent", "verdict": "PASS", "message": "Slope 2.9° within 2nd-order alluvial channel. Proper alignment."},
            {"agent": "Satellite Agent", "verdict": "WARN", "message": "Early construction excavation footprint detected; water impoundment not yet active."},
            {"agent": "Climate Agent", "verdict": "PASS", "message": "Dry construction window timed properly before upcoming monsoon season."},
            {"agent": "Chief Evaluator", "verdict": "REVIEW", "message": "Legitimate work in progress. Milestone payment recommended after superstructure completion."}
        ]
    },

    # --- 14. VALLEY CHECK DAM (HIGH CONFIDENCE VERIFIED) ---
    {
        "intervention_id": "BHU-KA-014",
        "asset_type": "Check Dam",
        "latitude": 14.2220,
        "longitude": 76.3920,
        "date_built": "2023-04-18",
        "status": "Completed",
        "claimed_cost_lakhs": 4.7,
        "image_url": "https://images.unsplash.com/photo-1578328819058-b69f3a3b0f6b?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "Trunk Stream Bed",
        "slope_degrees": 2.2,
        "dist_to_drainage_m": 9.0,
        "optical_cloud_cover_pct": 10.0,
        "ndwi_delta": 0.45,
        "status_color": "GREEN",
        "final_confidence_score": 97,
        "recommended_action": "Approve Funds",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "PASS", "message": "High quality masonry check dam with apron and wing walls verified (Confidence: 96%)."},
            {"agent": "Topo Agent", "verdict": "PASS", "message": "Slope 2.2° on main trunk stream bed (9m offset)."},
            {"agent": "Satellite Agent", "verdict": "PASS", "message": "Sentinel-2 confirms substantial surface water retention reservoir (+0.45 NDWI)."},
            {"agent": "Climate Agent", "verdict": "PASS", "message": "Prolonged dry season retention proves structural integrity and zero seepage leakage."},
            {"agent": "Chief Evaluator", "verdict": "APPROVED", "message": "Exemplary watershed structure with maximum ecological validation. Disburse full grant."}
        ]
    },

    # --- 15. DUPLICATE GEOTAG FRAUD ---
    {
        "intervention_id": "BHU-KA-015",
        "asset_type": "Check Dam",
        "latitude": 14.2410,
        "longitude": 76.3710,
        "date_built": "2023-09-12",
        "status": "Completed",
        "claimed_cost_lakhs": 4.6,
        "image_url": "https://images.unsplash.com/photo-1542601906990-b4d3fb778b09?auto=format&fit=crop&w=800&q=80",
        "terrain_type": "Knife-edge Mountain Crest",
        "slope_degrees": 38.0,
        "dist_to_drainage_m": 460.0,
        "optical_cloud_cover_pct": 6.0,
        "ndwi_delta": -0.04,
        "status_color": "RED",
        "final_confidence_score": 8,
        "recommended_action": "Flag for Field Audit",
        "agent_debate_log": [
            {"agent": "Vision Agent", "verdict": "PASS", "message": "Identical image hash to previously submitted claim BHU-KA-003."},
            {"agent": "Topo Agent", "verdict": "FAIL", "message": "Slope 38.0° on mountain divide, completely isolated from water flow."},
            {"agent": "Satellite Agent", "verdict": "FAIL", "message": "Zero surface moisture; spectral profile indicates steep quartzite outcrop."},
            {"agent": "Climate Agent", "verdict": "FAIL", "message": "Hydrological regime cannot support check dam functionality."},
            {"agent": "Chief Evaluator", "verdict": "REJECTED", "message": "CRITICAL REPLAY ATTACK: Duplicate photograph reused across multiple coordinates on mountain ridges. Severe fraud flagged."}
        ]
    }
]


def generate_time_series_for_case(case: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Generates a realistic 6-month monthly time series (NDVI, NDWI, CHIRPS rainfall mm)
    centered around date_built.
    """
    # 6 monthly intervals: -3, -2, -1 (pre), 0 (built), +1, +2 (post)
    status_col = case.get("status_color", "GREEN")
    is_puddle = case.get("intervention_id") == "BHU-KA-004"
    is_dry = case.get("intervention_id") == "BHU-KA-006"
    is_ridge = "Ridge" in case.get("terrain_type", "") or status_col == "RED"

    months = ["Month -3", "Month -2", "Month -1 (Pre)", "Month 0 (Built)", "Month +1", "Month +2 (Post)"]

    if status_col == "GREEN":
        # Healthy water retention + post-monsoon vegetation growth
        ndwi_values = [-0.18, -0.15, -0.12, 0.28, 0.35, 0.29]
        ndvi_values = [0.22, 0.25, 0.28, 0.36, 0.48, 0.52]
        rain_values = [15.2, 42.0, 118.5, 95.0, 18.0, 4.2]
    elif is_puddle:
        # Puddle fraud: NDWI spikes ONLY during extreme rain month, drops immediately to zero
        ndwi_values = [-0.20, -0.19, -0.18, 0.34, -0.16, -0.19]
        ndvi_values = [0.18, 0.19, 0.20, 0.22, 0.21, 0.19]
        rain_values = [10.0, 15.0, 32.0, 185.0, 8.0, 2.0]
    elif is_dry:
        # Dry dam: Heavy rain, but NDWI never rises (zero water retained)
        ndwi_values = [-0.15, -0.14, -0.15, -0.12, -0.14, -0.15]
        ndvi_values = [0.20, 0.21, 0.22, 0.24, 0.23, 0.21]
        rain_values = [20.0, 65.0, 140.0, 110.0, 35.0, 8.0]
    elif is_ridge:
        # Mountain ridge: constantly negative NDWI (bare rock), rain runs off immediately
        ndwi_values = [-0.28, -0.27, -0.29, -0.25, -0.28, -0.29]
        ndvi_values = [0.15, 0.16, 0.15, 0.18, 0.16, 0.15]
        rain_values = [22.0, 50.0, 130.0, 85.0, 12.0, 3.5]
    else: # Yellow / Review / Cloud
        ndwi_values = [-0.14, -0.12, -0.10, 0.18, 0.20, 0.16]
        ndvi_values = [0.24, 0.26, 0.27, 0.32, 0.38, 0.40]
        rain_values = [18.0, 38.0, 105.0, 82.0, 22.0, 6.0]

    series = []
    for m, w, v, r in zip(months, ndwi_values, ndvi_values, rain_values):
        series.append({
            "month": m,
            "ndwi": round(w, 2),
            "ndvi": round(v, 2),
            "rainfall_mm": round(r, 1),
        })
    return series


def seed_mock_csv():
    """Generates the mock_bhuvan_data.csv file."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    with open(CSV_PATH, mode="w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "intervention_id", "asset_type", "latitude", "longitude",
            "date_built", "status", "claimed_cost_lakhs", "image_url",
            "terrain_type", "slope_degrees", "dist_to_drainage_m",
            "status_color", "final_confidence_score", "recommended_action"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for case in KARNATAKA_WATERSHED_CASES:
            row = {k: case[k] for k in fieldnames}
            writer.writerow(row)

    print(f"[Seed] Successfully generated 15 Karnataka watershed cases at: {CSV_PATH}")


def load_all_cases() -> List[Dict[str, Any]]:
    """Returns all 15 cases formatted with their ecological time-series."""
    enriched = []
    for case in KARNATAKA_WATERSHED_CASES:
        item = dict(case)
        item["id"] = item["intervention_id"]
        item["ecological_time_series"] = generate_time_series_for_case(case)
        enriched.append(item)
    return enriched


if __name__ == "__main__":
    seed_mock_csv()
