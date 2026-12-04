"""Páginas de conteúdo do site (convertidas do Trabalho 1)."""
from datetime import timedelta, timezone

from flask import Blueprint, current_app, render_template

from ..extensions import db
from ..models import Ancestralidade, Classe, Comunidade, Personagem, Usuario

bp = Blueprint("main", __name__)

FUSO_BRASILIA = timezone(timedelta(hours=-3))


@bp.app_template_filter("data_br")
def data_br(valor, formato="%d/%m/%Y às %H:%M"):
    """Formata datas (salvas em UTC) no horário de Brasília."""
    if valor is None:
        return ""
    if valor.tzinfo is None:  # o SQLite devolve datas sem fuso
        valor = valor.replace(tzinfo=timezone.utc)
    return valor.astimezone(FUSO_BRASILIA).strftime(formato)


@bp.app_context_processor
def menu_de_classes():
    """Disponibiliza a lista de classes para o menu de todas as páginas."""
    return {"classes_menu": Classe.query.order_by(Classe.nome).all()}


@bp.route("/")
def index():
    estatisticas = {
        "jogadores": db.session.query(Usuario.id).count(),
        "fichas": db.session.query(Personagem.id).count(),
    }
    return render_template("index.html", estatisticas=estatisticas)


@bp.route("/regras")
def regras():
    return render_template("regras.html")


@bp.route("/ancestralidades")
def ancestralidades():
    lista = Ancestralidade.query.order_by(Ancestralidade.nome).all()
    return render_template("ancestralidades.html", ancestralidades=lista)


@bp.route("/comunidades")
def comunidades():
    lista = Comunidade.query.order_by(Comunidade.nome).all()
    return render_template("comunidades.html", comunidades=lista)


@bp.route("/dominios")
def dominios():
    return render_template("dominios.html")


@bp.route("/classes")
def classes():
    lista = Classe.query.order_by(Classe.nome).all()
    return render_template("classes/lista.html", classes=lista)


@bp.route("/classes/<slug>")
def classe(slug):
    classe = Classe.query.filter_by(slug=slug).first_or_404()
    current_app.logger.debug("Exibindo classe %s", classe.nome)
    return render_template("classes/detalhe.html", classe=classe)
