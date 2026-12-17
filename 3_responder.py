"""Executa sql/3_responder.sql: as duas perguntas são respondidas dentro do PostGIS."""
from pathlib import Path

from conexao import conectar

sql = Path("sql/3_responder.sql").read_text(encoding="utf-8")
with conectar().begin() as con:
    con.connection.cursor().execute(sql)  # direto no driver: o SQL tem %, que o SQLAlchemy leria como parâmetro
print("Perguntas respondidas.")
