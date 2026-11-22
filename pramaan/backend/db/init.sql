-- =============================================================================
-- Pramaan PostGIS Database Schema: Watershed Interventions & Terrain Verification
-- Problem Statement SIH26015: WDC-PMKSY 2.0 Monitoring
-- =============================================================================

-- Enable PostGIS spatial extensions
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- -----------------------------------------------------------------------------
-- 1. DEM ZONES / ELEVATION & SLOPE GRID
-- Models terrain elevation, slope, and geomorphic zones across Karnataka micro-watersheds
-- -----------------------------------------------------------------------------
DROP TABLE IF EXISTS dem_zones CASCADE;
CREATE TABLE dem_zones (
    id SERIAL PRIMARY KEY,
    zone_name VARCHAR(100) NOT NULL,
    elevation_meters DOUBLE PRECISION NOT NULL,
    slope_degrees DOUBLE PRECISION NOT NULL,
    is_valley_floor BOOLEAN NOT NULL DEFAULT true,
    geom GEOMETRY(Point, 4326) NOT NULL
);

CREATE INDEX idx_dem_zones_geom ON dem_zones USING gist (geom);

-- -----------------------------------------------------------------------------
-- 2. NATURAL DRAINAGE NETWORK
-- LineString geometries of stream channels, gullies, and thalwegs
-- -----------------------------------------------------------------------------
DROP TABLE IF EXISTS drainage_lines CASCADE;
CREATE TABLE drainage_lines (
    id SERIAL PRIMARY KEY,
    stream_name VARCHAR(100) NOT NULL,
    stream_order INT NOT NULL, -- Strahler stream order (1=gully head, 2=tributary, 3=main stream)
    geom GEOMETRY(LineString, 4326) NOT NULL
);

CREATE INDEX idx_drainage_lines_geom ON drainage_lines USING gist (geom);

-- -----------------------------------------------------------------------------
-- 3. INTERVENTIONS TABLE
-- Stores historical Bhuvan records and live Drishti uploads with audit results
-- -----------------------------------------------------------------------------
DROP TABLE IF EXISTS interventions CASCADE;
CREATE TABLE interventions (
    id VARCHAR(64) PRIMARY KEY,
    asset_type VARCHAR(64) NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    date_built DATE NOT NULL,
    status VARCHAR(64) NOT NULL,
    image_url TEXT,
    confidence_score INT DEFAULT 0,
    status_color VARCHAR(16) DEFAULT 'YELLOW',
    recommended_action VARCHAR(64) DEFAULT 'Pending Evaluation',
    terrain_notes TEXT,
    agent_debate_log JSONB,
    ecological_time_series JSONB,
    geom GEOMETRY(Point, 4326) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_interventions_geom ON interventions USING gist (geom);

-- =============================================================================
-- SEED DATA: Realistic Karnataka Watershed Micro-Catchment (Chitradurga / Deccan)
-- Center: 14.225° N, 76.398° E (Valley drainage network + sharp quartzite ridges)
-- =============================================================================

-- Drainage Network Lines (Main valley stream + 1st & 2nd order feeder gullies)
INSERT INTO drainage_lines (stream_name, stream_order, geom) VALUES
('Vedavati Micro-Stream Trunk', 3, ST_GeomFromText('LINESTRING(76.3880 14.2180, 76.3920 14.2220, 76.3980 14.2260, 76.4050 14.2300, 76.4120 14.2350)', 4326)),
('Northern Gully Tributary', 2, ST_GeomFromText('LINESTRING(76.3900 14.2340, 76.3940 14.2300, 76.3980 14.2260)', 4326)),
('Southern Catchment Runoff Channel', 2, ST_GeomFromText('LINESTRING(76.3950 14.2120, 76.3970 14.2190, 76.3980 14.2260)', 4326)),
('Eastern Secondary Stream', 1, ST_GeomFromText('LINESTRING(76.4020 14.2380, 76.4030 14.2330, 76.4050 14.2300)', 4326));

-- DEM Points: Low slope valley floor points (< 8°) vs Steep Rocky Ridge Crests (> 20°)
INSERT INTO dem_zones (zone_name, elevation_meters, slope_degrees, is_valley_floor, geom) VALUES
-- Valley Floors & Gully Beds (Ideal for Check Dams & Ponds)
('Valley Central Reach', 612.0, 2.4, true, ST_SetSRID(ST_MakePoint(76.3982, 14.2262), 4326)),
('Lower Valley Confluence', 598.0, 1.8, true, ST_SetSRID(ST_MakePoint(76.4051, 14.2302), 4326)),
('Gully Confluence Basin', 625.0, 3.5, true, ST_SetSRID(ST_MakePoint(76.3942, 14.2298), 4326)),
('Southern Lowland Depression', 605.0, 2.1, true, ST_SetSRID(ST_MakePoint(76.3972, 14.2192), 4326)),
('Eastern Alluvial Basin', 601.0, 2.9, true, ST_SetSRID(ST_MakePoint(76.4031, 14.2328), 4326)),
('Western Stream Headwater', 635.0, 4.8, true, ST_SetSRID(ST_MakePoint(76.3918, 14.2218), 4326)),
('Valley Foothill Flat', 618.0, 3.1, true, ST_SetSRID(ST_MakePoint(76.4005, 14.2275), 4326)),
('Percolation Aquifer Zone', 608.0, 2.0, true, ST_SetSRID(ST_MakePoint(76.4080, 14.2320), 4326)),

-- Steep Rocky Ridges & Mountain Crests (Zero catchment, physically impossible for dams)
('Chitradurga Granitic Ridge Crest', 892.0, 34.2, false, ST_SetSRID(ST_MakePoint(76.3750, 14.2450), 4326)),
('Rocky Cliff Escarpment', 840.0, 29.5, false, ST_SetSRID(ST_MakePoint(76.3780, 14.2480), 4326)),
('Northern Hillcrest Ridge', 870.0, 32.8, false, ST_SetSRID(ST_MakePoint(76.3820, 14.2520), 4326)),
('Knife-edge Mountain Divide', 915.0, 38.0, false, ST_SetSRID(ST_MakePoint(76.3710, 14.2410), 4326)),
('Dry Upper Scarp', 860.0, 27.4, false, ST_SetSRID(ST_MakePoint(76.3795, 14.2505), 4326));
