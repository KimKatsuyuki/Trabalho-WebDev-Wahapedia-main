"""Carga inicial do banco com o conteúdo do livro (classes, ancestralidades e
comunidades), a partir dos arquivos JSON em app/data/.

Comandos de terminal:
    flask --app run init-db    cria as tabelas e popula (se estiverem vazias)
    flask --app run reset-db   apaga tudo e recria (cuidado: apaga usuários e fichas)
"""
import json
from pathlib import Path

import click
from flask import current_app

from .extensions import db
from .models import Ancestralidade, Classe, Comunidade, Subclasse

PASTA_DADOS = Path(__file__).resolve().parent / "data"


def _ler(nome):
    with open(PASTA_DADOS / f"{nome}.json", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def popular_se_vazio():
    """Popula as tabelas de conteúdo apenas se ainda estiverem vazias."""
    if db.session.query(Classe.id).first() is not None:
        return False

    for dados in _ler("classes"):
        subclasses = dados.pop("subclasses")
        classe = Classe(**dados)
        classe.subclasses = [Subclasse(**s) for s in subclasses]
        db.session.add(classe)

    for dados in _ler("ancestralidades"):
        db.session.add(Ancestralidade(**dados))

    for dados in _ler("comunidades"):
        db.session.add(Comunidade(**dados))

    db.session.commit()
    current_app.logger.info(
        "Banco populado: %d classes, %d ancestralidades, %d comunidades",
        Classe.query.count(), Ancestralidade.query.count(), Comunidade.query.count(),
    )
    return True


def registrar_comandos(app):
    @app.cli.command("init-db")
    def init_db():
        """Cria as tabelas e carrega o conteúdo do livro."""
        db.create_all()
        if popular_se_vazio():
            click.echo("Banco criado e populado.")
        else:
            click.echo("Banco já estava populado.")

    @app.cli.command("reset-db")
    @click.confirmation_option(prompt="Isso apaga TODOS os usuários e fichas. Continuar?")
    def reset_db():
        """Apaga e recria todas as tabelas."""
        db.drop_all()
        db.create_all()
        popular_se_vazio()
        current_app.logger.warning("Banco de dados recriado via reset-db")
        click.echo("Banco recriado.")
