import duckdb
import subprocess

# create global cells geoparquet

query = """
    install spatial;
    load spatial;
    install h3 from community;
    load h3;

    COPY (
        with toplevel as (
            select h3_cell_to_children(unnest(h3_get_res0_cells()), 4) as cells
        ),
        toplevel_cells as (
            select unnest(cells) as cell from toplevel
        )
        select h3_h3_to_string(cell) as h3, ST_GeomFromText(h3_cell_to_boundary_wkt(cell)) geom from toplevel_cells
    )
    TO 'output.parquet' (FORMAT 'parquet');
"""

duckdb.query(query)

# convert geoparquet to shapefile

import geopandas as gpd
gdf = gpd.read_parquet("output.parquet")
gdf.to_file("output.shp")

# wrap dateline

subprocess.run(["ogr2ogr", "-wrapdateline", "-makevalid", "wrapped.shp", "output.shp"])

