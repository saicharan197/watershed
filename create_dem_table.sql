-- =============================================================================
-- SQL Script: Setup PostGIS Extension and DEM Data Table (dem_data)
-- =============================================================================

-- 1. Enable PostGIS Extension (spatial geometry functions)
CREATE EXTENSION IF NOT EXISTS postgis;

-- (Optional) Enable PostGIS Raster if working with full raster DEM files
CREATE EXTENSION IF NOT EXISTS postgis_raster;

-- 2. Drop existing dem_data table if recreating
DROP TABLE IF EXISTS dem_data CASCADE;

-- -----------------------------------------------------------------------------
-- PRIMARY SCHEMA: PostGIS Vector Point / Gridded DEM Table
-- -----------------------------------------------------------------------------
CREATE TABLE dem_data (
    id SERIAL PRIMARY KEY,
    elevation DOUBLE PRECISION NOT NULL,       -- Elevation in meters above sea level
    slope_degrees DOUBLE PRECISION NOT NULL,   -- Slope in degrees (0° = flat valley, 90° = vertical cliff)
    geom GEOMETRY(Point, 4326) NOT NULL        -- PostGIS Point Geometry in WGS 84 (SRID 4326)
);

-- Create a GIST spatial index for sub-millisecond spatial queries
CREATE INDEX dem_data_geom_gist ON dem_data USING gist (geom);

-- -----------------------------------------------------------------------------
-- SEED SAMPLE DATA: Matching Mock Bhuvan Watershed Points
-- (Longitude, Latitude) order for ST_MakePoint(X, Y)
-- -----------------------------------------------------------------------------

-- Valid Valley / Drainage Points (Mild slope < 10°, ideal for check dams & farm ponds):
INSERT INTO dem_data (elevation, slope_degrees, geom) VALUES
(620.5, 3.2, ST_SetSRID(ST_MakePoint(73.8524, 17.5512), 4326)),   -- BHU-WS-001 (Valley Check Dam)
(612.0, 2.1, ST_SetSRID(ST_MakePoint(73.8541, 17.5534), 4326)),   -- BHU-WS-002 (Valley Farm Pond)
(628.0, 4.5, ST_SetSRID(ST_MakePoint(73.8511, 17.5498), 4326)),   -- BHU-WS-003 (Valley Stream Confluence)
(605.0, 2.8, ST_SetSRID(ST_MakePoint(73.8562, 17.5551), 4326)),   -- BHU-WS-004 (Percolation Tank)
(638.0, 5.7, ST_SetSRID(ST_MakePoint(73.8539, 17.5582), 4326)),   -- BHU-WS-005 (Afforestation)
(642.0, 4.1, ST_SetSRID(ST_MakePoint(73.8499, 17.5481), 4326)),   -- BHU-WS-006 (Gully Plug)
(618.0, 3.8, ST_SetSRID(ST_MakePoint(73.8483, 17.5467), 4326)),   -- BHU-WS-007 (Valley Check Dam)
(608.0, 2.3, ST_SetSRID(ST_MakePoint(73.8575, 17.5568), 4326));   -- BHU-WS-008 (Farm Pond)

-- Invalid Steep Ridge Points (Steep slope > 25°, mountain crests with zero catchment):
INSERT INTO dem_data (elevation, slope_degrees, geom) VALUES
(945.0, 36.5, ST_SetSRID(ST_MakePoint(73.8320, 17.5750), 4326)),  -- BHU-WS-013 (Peak Crest Ridge)
(920.0, 28.4, ST_SetSRID(ST_MakePoint(73.8345, 17.5785), 4326)),  -- BHU-WS-014 (Knife-edge Ridge)
(960.0, 38.0, ST_SetSRID(ST_MakePoint(73.8290, 17.5712), 4326)),  -- BHU-WS-015 (Mountain Divide)
(910.0, 32.1, ST_SetSRID(ST_MakePoint(73.8380, 17.5810), 4326)),  -- BHU-WS-016 (Steep Rocky Scarp)
(955.0, 34.8, ST_SetSRID(ST_MakePoint(73.8275, 17.5695), 4326)),  -- BHU-WS-017 (Cliff Edge)
(970.0, 29.5, ST_SetSRID(ST_MakePoint(73.8410, 17.5830), 4326));  -- BHU-WS-018 (Ridge Crest)

-- -----------------------------------------------------------------------------
-- ALTERNATIVE RASTER SCHEMA (If importing GeoTIFF DEM via raster2pgsql):
-- raster2pgsql -s 4326 -I -C -M srtm_dem.tif dem_data | psql -d watershed_db
-- -----------------------------------------------------------------------------
-- CREATE TABLE dem_data (
--     rid SERIAL PRIMARY KEY,
--     rast raster
-- );
-- CREATE INDEX dem_data_rast_gist ON dem_data USING gist (ST_ConvexHull(rast));

