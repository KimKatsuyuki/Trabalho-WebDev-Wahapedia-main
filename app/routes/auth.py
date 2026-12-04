"""Cadastro, login e logout de usuários."""
from urllib.parse import urlsplit

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from ..extensions import db
from ..forms import CadastroForm, LoginForm
from ..models import Usuario

bp = Blueprint("auth", __name__)


def _destino_seguro(destino):
    """Só aceita redirecionar para caminhos internos do próprio site."""
    if destino and urlsplit(destino).netloc == "" and destino.startswith("/"):
        return destino
    return url_for("fichas.lista")


@bp.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if current_user.is_authenticated:
        return redirect(url_for("fichas.lista"))

    form = CadastroForm()
    if form.validate_on_submit():
        usuario = Usuario(nome=form.nome.data.strip(), email=form.email.data.strip().lower())
        usuario.definir_senha(form.senha.data)
        db.session.add(usuario)
        db.session.commit()
        current_app.logger.info("Novo usuário cadastrado: id=%s email=%s", usuario.id, usuario.email)

        login_user(usuario)
        flash(f"Conta criada! Boas-vindas, {usuario.nome}. Que tal criar sua primeira ficha?", "success")
        return redirect(url_for("fichas.nova"))

    if form.is_submitted() and form.errors:
        current_app.logger.debug("Cadastro inválido: %s", form.errors)
    return render_template("auth/cadastro.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("fichas.lista"))

    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        usuario = Usuario.query.filter_by(email=email).first()
        if usuario and usuario.verificar_senha(form.senha.data):
            login_user(usuario, remember=form.lembrar.data)
            current_app.logger.info("Login: id=%s email=%s", usuario.id, email)
            flash(f"Olá de novo, {usuario.nome}!", "success")
            return redirect(_destino_seguro(request.args.get("next")))

        current_app.logger.warning("Falha de login para %s (ip=%s)", email, request.remote_addr)
        flash("E-mail ou senha incorretos.", "danger")

    return render_template("auth/login.html", form=form)


@bp.route("/logout")
@login_required
def logout():
    current_app.logger.info("Logout: id=%s", current_user.id)
    logout_user()
    flash("Você saiu da sua conta.", "info")
    return redirect(url_for("main.index"))
