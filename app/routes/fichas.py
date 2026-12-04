"""Fichas de personagem: listar, criar, abrir (interativa), salvar e excluir."""
from flask import (Blueprint, abort, current_app, flash, jsonify, redirect, render_template,
                   request, url_for)
from flask_login import current_user, login_required

from ..extensions import db
from ..forms import ConfirmacaoForm, FichaForm, PersonagemForm
from ..models import ATRIBUTOS, Ancestralidade, Classe, Comunidade, Personagem

bp = Blueprint("fichas", __name__, url_prefix="/fichas")

CAMPOS_IDENTIFICACAO = ["nome", "pronomes", "nivel", "classe_id", "subclasse_id",
                        "ancestralidade_id", "comunidade_id"]
CAMPOS_FICHA = CAMPOS_IDENTIFICACAO + [
    "agilidade", "forca", "acuidade", "instinto", "presenca", "conhecimento",
    "evasao", "armadura", "armadura_marcada", "limiar_moderado", "limiar_grave",
    "proficiencia", "pv_maximo", "pv_marcados", "fadiga_maxima", "fadiga_marcada",
    "esperanca", "experiencias", "armas", "inventario", "ouro", "anotacoes",
]


def _dados_do_livro():
    """Classes, ancestralidades e comunidades em formato JSON para o JavaScript da ficha."""
    return {
        "classes": {c.id: c.para_dict() for c in Classe.query.all()},
        "ancestralidades": {a.id: a.para_dict() for a in Ancestralidade.query.all()},
        "comunidades": {c.id: c.para_dict() for c in Comunidade.query.all()},
    }


def _ficha_do_usuario(ficha_id):
    ficha = db.get_or_404(Personagem, ficha_id)
    if ficha.usuario_id != current_user.id:
        current_app.logger.warning(
            "Usuário %s tentou acessar a ficha %s de outro usuário", current_user.id, ficha_id)
        abort(403)
    return ficha


def _eh_ajax():
    return request.headers.get("X-Requested-With") == "XMLHttpRequest"


def _limpa(valor):
    return valor.strip() if isinstance(valor, str) else valor


@bp.route("/")
@login_required
def lista():
    return render_template("fichas/lista.html", fichas=current_user.personagens,
                           form_excluir=ConfirmacaoForm())


@bp.route("/nova", methods=["GET", "POST"])
@login_required
def nova():
    form = PersonagemForm()
    # Atalho vindo da página de uma classe: /fichas/nova?classe=<id>
    if request.method == "GET" and request.args.get("classe", type=int):
        form.classe_id.data = request.args.get("classe", type=int)

    if form.validate_on_submit():
        ficha = Personagem(usuario_id=current_user.id)
        for campo in CAMPOS_IDENTIFICACAO:
            setattr(ficha, campo, _limpa(getattr(form, campo).data))
        ficha.classe = db.session.get(Classe, form.classe_id.data)
        ficha.aplicar_padroes_da_classe()
        db.session.add(ficha)
        db.session.commit()
        current_app.logger.info("Ficha criada: id=%s '%s' (%s) por usuário %s",
                                ficha.id, ficha.nome, ficha.classe.nome, current_user.id)
        flash(f"Ficha de {ficha.nome} criada! Agora distribua os atributos e salve.", "success")
        return redirect(url_for("fichas.ver", ficha_id=ficha.id))

    if form.is_submitted() and form.errors:
        current_app.logger.debug("Nova ficha inválida: %s", form.errors)
    return render_template("fichas/nova.html", form=form, dados=_dados_do_livro())


@bp.route("/<int:ficha_id>")
@login_required
def ver(ficha_id):
    ficha = _ficha_do_usuario(ficha_id)
    form = FichaForm(obj=ficha)
    return render_template("fichas/ficha.html", ficha=ficha, form=form, atributos=ATRIBUTOS,
                           dados=_dados_do_livro(), form_excluir=ConfirmacaoForm())


@bp.route("/<int:ficha_id>/salvar", methods=["POST"])
@login_required
def salvar(ficha_id):
    ficha = _ficha_do_usuario(ficha_id)
    form = FichaForm()

    if not form.validate_on_submit():
        current_app.logger.info("Ficha %s não salva, erros de validação: %s", ficha_id, form.errors)
        if _eh_ajax():
            return jsonify(ok=False, mensagem="Corrija os campos destacados.", erros=form.errors), 400
        flash("Não foi possível salvar: confira os campos destacados.", "danger")
        return render_template("fichas/ficha.html", ficha=ficha, form=form, atributos=ATRIBUTOS,
                               dados=_dados_do_livro(), form_excluir=ConfirmacaoForm()), 400

    for campo in CAMPOS_FICHA:
        setattr(ficha, campo, _limpa(getattr(form, campo).data))
    db.session.commit()
    current_app.logger.info("Ficha salva: id=%s '%s' por usuário %s", ficha.id, ficha.nome,
                            current_user.id)

    if _eh_ajax():
        from .main import data_br
        return jsonify(ok=True, mensagem="Ficha salva!",
                       salvo_em=data_br(ficha.atualizado_em, "%H:%M"))
    flash("Ficha salva!", "success")
    return redirect(url_for("fichas.ver", ficha_id=ficha.id))


@bp.route("/<int:ficha_id>/excluir", methods=["POST"])
@login_required
def excluir(ficha_id):
    ficha = _ficha_do_usuario(ficha_id)
    form = ConfirmacaoForm()
    if form.validate_on_submit():
        nome = ficha.nome
        db.session.delete(ficha)
        db.session.commit()
        current_app.logger.info("Ficha excluída: id=%s '%s' por usuário %s",
                                ficha_id, nome, current_user.id)
        flash(f"A ficha de {nome} foi excluída.", "info")
    return redirect(url_for("fichas.lista"))
