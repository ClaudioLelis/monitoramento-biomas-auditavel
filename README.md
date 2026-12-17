# Monitoramento de biomas auditável

Um mapa oficial só serve para decidir se alguém consegue conferir de onde veio cada número.
Este estudo testa isso com a supressão de vegetação nativa em **Juiz de Fora (MG)**, registrada pelo PRODES, do INPE.

1. **Quanto de Mata Atlântica o PRODES registrou como suprimida no município, e em que anos?**
2. **Quando um registro parece ter defeito, o defeito está no mapa ou no caminho até ele?**

Projeto pessoal de estudo (dezembro de 2026), para praticar PostGIS e QGIS. Não tem vínculo com o INPE nem com o IBGE.

## O que encontrei

**1.** 3.384 hectares em 1.017 registros, de 2004 a 2025: [tabela por ano](saida/supressao_por_ano.csv).

**2.** O defeito estava no caminho. Baixei os mesmos registros em dois formatos e apliquei as mesmas regras:

| Regra | GeoJSON | Shapefile |
|---|---:|---:|
| Contorno inválido | 123 | 0 |
| Área calculada difere mais de 1% da declarada | 669 | 0 |
| Sobreposição acima de 100 m² | 3 | 0 |
| **Registros com algum alerta** | **716** | **0** |

O serviço entrega o GeoJSON com as coordenadas arredondadas em 4 casas decimais, cerca de 10 metros. Em polígonos
pequenos, isso basta para cruzar contornos e mudar a área. **O dado do INPE está íntegro; o formato de entrega é que
muda o resultado.** Cada alerta vem com o motivo por escrito: [alertas.csv](saida/alertas.csv).

Por isso a pergunta 1 foi respondida com o Shapefile.

## Como funciona

| Etapa | Arquivo | O que faz |
|---|---|---|
| 1 | `1_baixar.py` | Baixa o limite do município (IBGE) e os registros do PRODES (INPE) nos dois formatos |
| 2 | `2_carregar.py` | Grava tudo no PostGIS, sem corrigir nada |
| 3 | `sql/3_responder.sql` | Recorta pelo município, mede as áreas e aplica as regras |
| 4 | `4_conferir_exportar.py` | Refaz o total por outro método e exporta CSV e GeoPackage |

## Como rodar

Requer Docker e Python 3.12.

```bash
docker compose up -d --wait
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python 1_baixar.py
.venv/bin/python 2_carregar.py
.venv/bin/python 3_responder.py
.venv/bin/python 4_conferir_exportar.py
```

O mapa fica em `saida/mapa.gpkg`, para abrir no QGIS. Para desligar o banco: `docker compose stop`.
Para outro município da Mata Atlântica, troque `MUNICIPIO` e `UF` em `1_baixar.py`.

## Limites

- **Não leia a tabela como tendência.** O mapeamento não foi feito todos os anos, e um registro pode reunir a supressão
  de mais de um ano.
- As regras conferem a consistência do registro. Elas não dizem se houve supressão no local: isso exige olhar a imagem.
- Os limites de 1% e 100 m² são escolhas deste estudo.
- Os dados foram baixados em 17/12/2026. O INPE atualiza a base, e os números podem mudar.

## Fontes

- INPE, TerraBrasilis: PRODES Mata Atlântica, camada `yearly_deforestation`.
- IBGE: Malha Municipal 2024.

## Como este repositório funciona

Toda mudança começa por uma issue, é feita em branch própria e entra por pull request, com o aceite do responsável.

- [Governança](GOVERNANCA.md): quem decide, autoria, uso de IA e Regras de Ouro
- [Como contribuir](CONTRIBUTING.md)
