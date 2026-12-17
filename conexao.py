"""Endereço do banco de estudo (o mesmo do docker-compose.yml)."""
import os

from sqlalchemy import create_engine

URL = os.getenv("BANCO_URL", "postgresql+psycopg://estudo:estudo@127.0.0.1:5433/biomas")


def conectar():
    return create_engine(URL)
