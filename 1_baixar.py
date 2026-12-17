"""Baixa a malha municipal do IBGE (Shapefile) e os registros do PRODES Mata Atlântica (INPE, via WFS),
estes em dois formatos: GeoJSON e Shapefile."""
import time
import zipfile
from pathlib import Path

import geopandas as gpd
import requests

MUNICIPIO, UF = "Juiz de Fora", "MG"
IBGE = ("https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/"
        f"municipio_2024/UFs/{UF}/{UF}_Municipios_2024.zip")
INPE = "https://terrabrasilis.dpi.inpe.br/geoserver/prodes-mata-atlantica-nb/ows"
CAMADA = "prodes-mata-atlantica-nb:yearly_deforestation"

dados = Path("dados")
(dados / "brutos").mkdir(parents=True, exist_ok=True)

zip_ibge = dados / "brutos" / f"{UF}_Municipios_2024.zip"
if not zip_ibge.exists():
    resposta = requests.get(IBGE, timeout=300)
    resposta.raise_for_status()
    zip_ibge.write_bytes(resposta.content)
with zipfile.ZipFile(zip_ibge) as z:
    z.extractall(dados / "municipios")

malha = gpd.read_file(dados / "municipios" / f"{UF}_Municipios_2024.shp")
municipio = malha[malha["NM_MUN"] == MUNICIPIO]
assert len(municipio) == 1, f"Município não encontrado: {MUNICIPIO}"
municipio.to_file(dados / "municipio.gpkg", driver="GPKG")

# O WFS recebe um retângulo; o recorte exato pelo limite do município é feito depois, no PostGIS.
retangulo = ",".join(str(v) for v in municipio.total_bounds) + ",EPSG:4674"


def baixar_prodes(formato, valida):
    """Pede a mesma camada em um formato; insiste, porque o serviço às vezes responde com página de erro."""
    parametros = dict(service="WFS", version="1.0.0", request="GetFeature", typeName=CAMADA,
                      outputFormat=formato, bbox=retangulo)
    for tentativa in range(1, 16):
        try:
            conteudo = requests.get(INPE, params=parametros, timeout=180).content
            if valida(conteudo):
                return conteudo
        except requests.RequestException:
            pass
        print(f"{formato}, tentativa {tentativa}: sem resposta válida, tentando de novo...")
        time.sleep(8)
    raise SystemExit("O serviço do INPE está fora do ar. Tente mais tarde.")


# A mesma camada, entregue de dois jeitos. Comparar os dois é a pergunta 2.
(dados / "prodes.json").write_bytes(baixar_prodes("application/json", lambda c: c.lstrip().startswith(b"{")))
pacote = dados / "brutos" / "prodes_shapefile.zip"
pacote.write_bytes(baixar_prodes("SHAPE-ZIP", lambda c: c.startswith(b"PK")))
with zipfile.ZipFile(pacote) as z:
    z.extractall(dados / "prodes_shapefile")

n_json = len(gpd.read_file(dados / "prodes.json"))
n_shp = len(gpd.read_file(dados / "prodes_shapefile"))
print("Registros do PRODES no retângulo:", n_json, "em GeoJSON e", n_shp, "em Shapefile")
assert n_json == n_shp, "As duas entregas têm quantidades diferentes: rode de novo"
