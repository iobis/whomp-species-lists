import duckdb

resolution = 5

def get_species_lists_for_shapefile(shapefile_path: str, speciesgrids_path: str):

    query = f"""
        install spatial;
        load spatial;
        install h3 from community;
        load h3;

        drop table if exists shapes;
        drop table if exists species;
        
        create temp table shapes as (
            with polygons as (
                select
                    ID as id,
                    Name as name,
                    ST_AsText(ST_FlipCoordinates(ST_Transform((unnest(ST_Dump(geom))).geom, 'ESRI:54009', 'EPSG:4326'))) AS wkt
                from '{ shapefile_path }'
            )
            select id, name, unnest(h3_polygon_wkt_to_cells_experimental_string(wkt, { resolution }, 'overlap')) as cell
            from polygons
        );

        create temp table species as (
            select kingdom, phylum, class, "order", family, genus, species, AphiaID, h3_cell_to_parent(cell, { resolution }) as cell
            from read_parquet('{ speciesgrids_path }')
            group by kingdom, phylum, class, "order", family, genus, species, AphiaID, h3_cell_to_parent(cell, { resolution })
        );

        select id as area_id, name as area_name, kingdom, phylum, class, "order", family, genus, species, AphiaID as aphiaid
        from shapes
        inner join species
        on shapes.cell = species.cell
        group by id, name, kingdom, phylum, class, "order", family, genus, species, AphiaID
        order by id, name, kingdom, phylum, class, "order", family, genus, species;
    """
    df = duckdb.query(query).to_df()
    return df


def summarize(df, output_path):
    summary = df.groupby("area_name").size().reset_index(name="species")
    summary.to_csv(output_path, sep="\t", index=False)


df = get_species_lists_for_shapefile("shapefiles/wh_nat_marine/WH_Natural_v2_marine.shp", "/Volumes/acasis/speciesgrids/h3_7/*")
df.to_csv("output/wh_nat_marine.tsv", sep="\t", index=False)
summarize(df, "output/wh_nat_marine_summary.tsv")


df = get_species_lists_for_shapefile("shapefiles/wh_cult_marine/WH_Cultural_v2_marine.shp", "/Volumes/acasis/speciesgrids/h3_7/*")
df.to_csv("output/wh_cult_marine.tsv", sep="\t", index=False)
summarize(df, "output/wh_cult_marine_summary.tsv")

df = get_species_lists_for_shapefile("shapefiles/geoparks_marine/UGGP_v2_marine.shp", "/Volumes/acasis/speciesgrids/h3_7/*")
df.to_csv("output/geoparks_marine.tsv", sep="\t", index=False)
summarize(df, "output/geoparks_marine_summary.tsv")

df = get_species_lists_for_shapefile("shapefiles/biosphere_marine/BRmay25_v2_marine.shp", "/Volumes/acasis/speciesgrids/h3_7/*")
df.to_csv("output/biosphere_marine.tsv", sep="\t", index=False)
summarize(df, "output/biosphere_marine_summary.tsv")
