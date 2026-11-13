#!/usr/bin/env python3
"""
generate_mock_bhuvan_data.py
----------------------------
Generates a mock dataset ('mock_bhuvan_data.csv') simulating geospatial intervention 
records from ISRO's Bhuvan geoportal for watershed monitoring systems.

Dataset contains 20 intervention records with:
- intervention_id: Unique identifier
- type: Type of intervention (Check Dam, Farm Pond, Afforestation, etc.)
- latitude, longitude: Coordinates representing valley floors (valid) vs steep ridges (invalid)
- date_built: Construction completion / survey date (YYYY-MM-DD)
- status: Current operational status
- mock_image_url: Placeholder URL for site verification photos
"""

import csv
from pathlib import Path

# Coordinates are modeled around a typical watershed in the Western Ghats / Deccan transition zone
# (approx 17.55°N, 73.85°E) with distinct valley drainage paths and surrounding steep ridges.

DATA = [
    # --- VALID INTERVENTIONS (Valley floors, stream channels, low slope catchments) ---
    {
        "intervention_id": "BHU-WS-001",
        "type": "Check Dam",
        "latitude": 17.55120,
        "longitude": 73.85240,
        "date_built": "2023-01-15",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/2b6cb0/ffffff?text=Check+Dam+001",
        "terrain_notes": "Valley floor, 2nd order stream bed (VALID)",
    },
    {
        "intervention_id": "BHU-WS-002",
        "type": "Farm Pond",
        "latitude": 17.55340,
        "longitude": 73.85410,
        "date_built": "2023-02-10",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/2b6cb0/ffffff?text=Farm+Pond+002",
        "terrain_notes": "Lowland agricultural depression, high runoff catchment (VALID)",
    },
    {
        "intervention_id": "BHU-WS-003",
        "type": "Check Dam",
        "latitude": 17.54980,
        "longitude": 73.85110,
        "date_built": "2023-03-22",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/2b6cb0/ffffff?text=Check+Dam+003",
        "terrain_notes": "Main gully confluence in valley (VALID)",
    },
    {
        "intervention_id": "BHU-WS-004",
        "type": "Percolation Tank",
        "latitude": 17.55510,
        "longitude": 73.85620,
        "date_built": "2023-04-05",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/2b6cb0/ffffff?text=Percolation+Tank+004",
        "terrain_notes": "Gentle valley foothill slope (< 3% slope) (VALID)",
    },
    {
        "intervention_id": "BHU-WS-005",
        "type": "Afforestation",
        "latitude": 17.55820,
        "longitude": 73.85390,
        "date_built": "2022-11-18",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/2f855a/ffffff?text=Afforestation+005",
        "terrain_notes": "Valley buffer zone / riparian plantation (VALID)",
    },
    {
        "intervention_id": "BHU-WS-006",
        "type": "Gully Plug",
        "latitude": 17.54810,
        "longitude": 73.84990,
        "date_built": "2023-05-14",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/2b6cb0/ffffff?text=Gully+Plug+006",
        "terrain_notes": "Upstream incised gully in valley head (VALID)",
    },
    {
        "intervention_id": "BHU-WS-007",
        "type": "Check Dam",
        "latitude": 17.54670,
        "longitude": 73.84830,
        "date_built": "2023-06-30",
        "status": "Under Construction",
        "mock_image_url": "https://placehold.co/600x400/d69e2e/ffffff?text=Check+Dam+007",
        "terrain_notes": "Valley drainage thalweg (VALID)",
    },
    {
        "intervention_id": "BHU-WS-008",
        "type": "Farm Pond",
        "latitude": 17.55680,
        "longitude": 73.85750,
        "date_built": "2023-08-12",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/2b6cb0/ffffff?text=Farm+Pond+008",
        "terrain_notes": "Valley bottom alluvial soil (VALID)",
    },
    {
        "intervention_id": "BHU-WS-009",
        "type": "Contour Trench",
        "latitude": 17.56100,
        "longitude": 73.85180,
        "date_built": "2022-10-04",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/2f855a/ffffff?text=Contour+Trench+009",
        "terrain_notes": "Mid-slope contour line in catchment (VALID)",
    },
    {
        "intervention_id": "BHU-WS-010",
        "type": "Check Dam",
        "latitude": 17.54490,
        "longitude": 73.84710,
        "date_built": "2023-09-19",
        "status": "Needs Maintenance",
        "mock_image_url": "https://placehold.co/600x400/e53e3e/ffffff?text=Check+Dam+010",
        "terrain_notes": "Low-elevation drainage exit of micro-watershed (VALID)",
    },
    {
        "intervention_id": "BHU-WS-011",
        "type": "Afforestation",
        "latitude": 17.55950,
        "longitude": 73.85500,
        "date_built": "2023-07-21",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/2f855a/ffffff?text=Afforestation+011",
        "terrain_notes": "Degraded community land in valley margin (VALID)",
    },
    {
        "intervention_id": "BHU-WS-012",
        "type": "Percolation Tank",
        "latitude": 17.55210,
        "longitude": 73.85320,
        "date_built": "2024-01-10",
        "status": "Proposed",
        "mock_image_url": "https://placehold.co/600x400/718096/ffffff?text=Percolation+Tank+012",
        "terrain_notes": "Valley aquifer recharge zone (VALID)",
    },

    # --- INVALID INTERVENTIONS (Steep mountain ridges, crests, zero catchment areas) ---
    {
        "intervention_id": "BHU-WS-013",
        "type": "Check Dam",
        "latitude": 17.57500,
        "longitude": 73.83200,
        "date_built": "2023-02-14",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/e53e3e/ffffff?text=Check+Dam+013+INVALID",
        "terrain_notes": "Peak crest / knife-edge ridge, slope > 35%, zero upstream catchment (INVALID)",
    },
    {
        "intervention_id": "BHU-WS-014",
        "type": "Farm Pond",
        "latitude": 17.57850,
        "longitude": 73.83450,
        "date_built": "2023-05-18",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/e53e3e/ffffff?text=Farm+Pond+014+INVALID",
        "terrain_notes": "Narrow ridge top, water cannot accumulate, landslide-prone (INVALID)",
    },
    {
        "intervention_id": "BHU-WS-015",
        "type": "Check Dam",
        "latitude": 17.57120,
        "longitude": 73.82900,
        "date_built": "2023-08-25",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/e53e3e/ffffff?text=Check+Dam+015+INVALID",
        "terrain_notes": "Mountain divide / watershed boundary ridge line (INVALID)",
    },
    {
        "intervention_id": "BHU-WS-016",
        "type": "Farm Pond",
        "latitude": 17.58100,
        "longitude": 73.83800,
        "date_built": "2023-11-02",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/e53e3e/ffffff?text=Farm+Pond+016+INVALID",
        "terrain_notes": "Steep rocky scarp / summit plateau rim (INVALID)",
    },
    {
        "intervention_id": "BHU-WS-017",
        "type": "Check Dam",
        "latitude": 17.56950,
        "longitude": 73.82750,
        "date_built": "2024-02-19",
        "status": "Under Construction",
        "mock_image_url": "https://placehold.co/600x400/e53e3e/ffffff?text=Check+Dam+017+INVALID",
        "terrain_notes": "Steep escarpment cliff edge, no natural stream line (INVALID)",
    },
    {
        "intervention_id": "BHU-WS-018",
        "type": "Percolation Tank",
        "latitude": 17.58300,
        "longitude": 73.84100,
        "date_built": "2023-06-11",
        "status": "Proposed",
        "mock_image_url": "https://placehold.co/600x400/e53e3e/ffffff?text=Percolation+Tank+018+INVALID",
        "terrain_notes": "Ridge crest with hard rock base, zero percolation potential (INVALID)",
    },
    {
        "intervention_id": "BHU-WS-019",
        "type": "Check Dam",
        "latitude": 17.57350,
        "longitude": 73.83050,
        "date_built": "2023-10-15",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/e53e3e/ffffff?text=Check+Dam+019+INVALID",
        "terrain_notes": "Inter-basin divide ridge, severe slope > 40% (INVALID)",
    },
    {
        "intervention_id": "BHU-WS-020",
        "type": "Farm Pond",
        "latitude": 17.58520,
        "longitude": 73.84320,
        "date_built": "2024-03-01",
        "status": "Completed",
        "mock_image_url": "https://placehold.co/600x400/e53e3e/ffffff?text=Farm+Pond+020+INVALID",
        "terrain_notes": "Exposed high ridge line without inflow drainage (INVALID)",
    },
]

REQUIRED_COLUMNS = [
    "intervention_id",
    "type",
    "latitude",
    "longitude",
    "date_built",
    "status",
    "mock_image_url",
]


def generate_csv(output_path: str = "mock_bhuvan_data.csv") -> Path:
    """Generates the mock Bhuvan CSV file."""
    target_path = Path(output_path).resolve()

    with open(target_path, mode="w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(
            csvfile,
            fieldnames=REQUIRED_COLUMNS,
            extrasaction="ignore"  # ignores extra keys like 'terrain_notes'
        )
        writer.writeheader()
        writer.writerows(DATA)

    print(f"Successfully generated {len(DATA)} records at: {target_path}")
    print("\nSummary of Generated Interventions:")
    print("-" * 65)
    print(f"{'ID':<12} | {'Type':<18} | {'Lat, Lon':<20} | Terrain Type")
    print("-" * 65)
    for row in DATA:
        is_invalid = "(INVALID)" in row["terrain_notes"]
        category = "Ridge [INVALID]" if is_invalid else "Valley [VALID]"
        coords = f"{row['latitude']:.4f}, {row['longitude']:.4f}"
        print(f"{row['intervention_id']:<12} | {row['type']:<18} | {coords:<20} | {category}")
    print("-" * 65)
    return target_path


if __name__ == "__main__":
    generate_csv()

