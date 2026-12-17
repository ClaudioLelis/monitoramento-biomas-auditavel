"""Confere as contas por um segundo método e exporta CSV e GeoPackage (para o QGIS)."""
import geopandas as gpd
import pandas as pd

from conexao import conectar

REGRAS = {"r_contorno": "Contorno inválido", "r_area": "Área calculada difere mais de 1% da declarada",
          "r_sobreposicao": "Sobreposição acima de 100 m²"}

banco = conectar()
recorte = gpd.read_postgis("SELECT * FROM recorte WHERE origem = 'shapefile'", banco, geom_col="geom")
auditoria = gpd.read_postgis("SELECT * FROM auditoria ORDER BY origem, alertas DESC, uuid", banco, geom_col="geom")
municipio = gpd.read_postgis("SELECT * FROM municipio", banco, geom_col="geom")
recorte["ano"] = recorte["ano"].astype(int)
auditoria["ano"] = auditoria["ano"].astype(int)
por_ano = recorte.groupby("ano").agg(registros=("uuid", "count"), area_ha=("area_ha", "sum")).reset_index()

# Conferência: o mesmo recorte refeito só com GeoPandas, em projeção de área igual (EPSG:6933).
bruto = gpd.read_file("dados/prodes_shapefile").to_crs(4674)
outro = gpd.overlay(bruto, municipio[["geom"]].rename_geometry("geometry"), keep_geom_type=True).to_crs(6933).area.sum() / 1e4
total = por_ano.area_ha.sum()
print(f"Pergunta 1. Total: {total:.1f} ha no PostGIS, {outro:.1f} ha no GeoPandas")
assert abs(total / outro - 1) < 0.001, "Os dois métodos discordam"
print(por_ano.round(1).to_string(index=False))

comparacao = auditoria.groupby("origem")[list(REGRAS)].count().T.rename(index=REGRAS)
comparacao.loc["Registros com algum alerta"] = auditoria[auditoria.alertas > 0].groupby("origem").size()
comparacao = comparacao.fillna(0).astype(int)
comparacao.index.name = "regra"
print(f"\nPergunta 2. Os mesmos {auditoria.uuid.nunique()} registros, em duas entregas:")
print(comparacao.to_string())

por_ano.round(1).to_csv("saida/supressao_por_ano.csv", index=False)
comparacao.to_csv("saida/comparacao_formatos.csv")
auditoria[auditoria.alertas > 0][["origem", "uuid", "ano", "area_declarada_ha", "area_calculada_ha", "alertas", "motivos"]] \
    .round(3).to_csv("saida/alertas.csv", index=False)
camadas = {"municipio": municipio, "supressao": recorte,
           "auditoria_geojson": auditoria[auditoria.origem == "geojson"],
           "auditoria_shapefile": auditoria[auditoria.origem == "shapefile"]}
for nome, camada in camadas.items():
    camada.to_file("saida/mapa.gpkg", layer=nome, driver="GPKG")
