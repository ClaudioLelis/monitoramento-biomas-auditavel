-- PREPARO: guardar o original (geom) e criar uma versão corrigida (geom_ok) para medir e cruzar.
ALTER TABLE prodes ADD COLUMN geom_ok geometry(MultiPolygon, 4674);
UPDATE prodes SET geom_ok = ST_Multi(ST_CollectionExtract(ST_MakeValid(geom), 3));
CREATE INDEX prodes_gix ON prodes USING gist (geom_ok);
ANALYZE prodes;

-- PERGUNTA 1: quanto de supressão o PRODES registrou dentro do município, por ano?
CREATE TABLE recorte AS
SELECT p.origem, p.uuid, p.ano,
       ST_Multi(ST_CollectionExtract(ST_Intersection(p.geom_ok, m.geom), 3))::geometry(MultiPolygon, 4674) AS geom
FROM prodes p JOIN municipio m ON ST_Intersects(p.geom_ok, m.geom);
DELETE FROM recorte WHERE ST_IsEmpty(geom);
ALTER TABLE recorte ADD COLUMN area_ha double precision;
UPDATE recorte SET area_ha = ST_Area(geom::geography) / 1e4;   -- geography: área sobre o elipsoide, em m²

-- PERGUNTA 2: o registro parece ter defeito? Cada regra devolve o motivo por escrito.
-- As mesmas regras valem para as duas entregas. Os limites (1% e 100 m²) são escolhas deste estudo, não do INPE.
CREATE TABLE auditoria AS
WITH alvo AS (
    SELECT p.*, ST_Area(p.geom_ok::geography) AS m2
    FROM prodes p JOIN (SELECT DISTINCT uuid FROM recorte WHERE origem = 'shapefile') r USING (uuid)
),
sobreposicao AS (
    SELECT a.origem, a.uuid, sum(ST_Area(ST_Intersection(a.geom_ok, b.geom_ok)::geography)) AS m2
    FROM alvo a
    JOIN prodes b ON a.origem = b.origem AND a.uuid <> b.uuid AND ST_Intersects(a.geom_ok, b.geom_ok)
    GROUP BY a.origem, a.uuid
),
regras AS (
    SELECT a.origem, a.uuid, a.ano, a.satelite,
        a.area_declarada_km2 * 100 AS area_declarada_ha,
        a.m2 / 1e4 AS area_calculada_ha,
        CASE WHEN NOT ST_IsValid(a.geom)
             THEN 'contorno inválido: ' || ST_IsValidReason(a.geom) END AS r_contorno,
        CASE WHEN abs(a.m2 / 1e6 / a.area_declarada_km2 - 1) > 0.01
             THEN format('área calculada difere %s%% da declarada',
                         round((100 * abs(a.m2 / 1e6 / a.area_declarada_km2 - 1))::numeric, 1)) END AS r_area,
        CASE WHEN s.m2 > 100
             THEN format('sobrepõe outro registro em %s m²', round(s.m2::numeric)) END AS r_sobreposicao,
        a.geom_ok AS geom
    FROM alvo a LEFT JOIN sobreposicao s USING (origem, uuid)
)
SELECT *, num_nonnulls(r_contorno, r_area, r_sobreposicao) AS alertas,
       concat_ws('; ', r_contorno, r_area, r_sobreposicao) AS motivos
FROM regras;
