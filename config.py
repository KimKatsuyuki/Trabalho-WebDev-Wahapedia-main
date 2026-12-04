"""Configurações da aplicação.

Os valores sensíveis vêm do arquivo .env (carregado com python-dotenv).
Veja o modelo em .env.example.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    # Chave usada para assinar a sessão e os tokens CSRF do Flask-WTF
    SECRET_KEY = os.getenv("SECRET_KEY", "ADMIN123")

    # Banco de dados: SQLite dentro da pasta instance/ por padrão
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", f"sqlite:///{BASE_DIR / 'instance' / 'daggerheart.db'}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Log
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
    LOG_FILE = os.getenv("LOG_FILE", str(BASE_DIR / "logs" / "app.log"))

    # Flask-WTF: o token CSRF não expira enquanto a ficha estiver aberta
    WTF_CSRF_TIME_LIMIT = None


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    LOG_FILE = str(BASE_DIR / "logs" / "test.log")
