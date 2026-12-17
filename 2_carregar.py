"""Grava no PostGIS o município e as duas entregas do PRODES, sem corrigir nada: os defeitos são parte da pergunta."""
import geopandas as gpd
import pandas as pd
from sqlalchemy import text

from conexao import conectar

municipio = gpd.read_file("dados/municipio.gpkg")[["CD_MUN", "NM_MUN", "AREA_KM2", "geometry"]]
municipio.columns = ["codigo", "nome", "area_ibge_km2", "geom"]

partes = []
for origem, caminho in {"geojson": "dados/prodes.json", "shapefile": "dados/prodes_shapefile"}.items():
    p = gpd.read_file(caminho).set_crs(4674, allow_override=True)
    p = p[["uuid", "year", "satellite", "area_km", "geometry"]]
    p.insert(0, "origem", origem)
    partes.append(p)
prodes = pd.concat(partes, ignore_index=True)
prodes.columns = ["origem", "uuid", "ano", "satelite", "area_declarada_km2", "geom"]

banco = conectar()
with banco.begin() as con:
    con.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
    con.execute(text("DROP TABLE IF EXISTS auditoria, recorte, prodes, municipio"))
municipio.set_geometry("geom").to_crs(4674).to_postgis("municipio", banco, index=False)
prodes.set_geometry("geom").to_postgis("prodes", banco, index=False)
print("Carregados:", prodes.groupby("origem").size().to_dict())
