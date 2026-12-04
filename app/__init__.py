"""Fábrica da aplicação Flask (application factory)."""
import logging
import time
from logging.handlers import RotatingFileHandler
from pathlib import Path

from flask import Flask, flash, g, jsonify, redirect, render_template, request, url_for
from flask_login import current_user
from flask_wtf.csrf import CSRFError

from config import Config
from .extensions import csrf, db, login_manager


def configurar_log(app):
    """Configura o log em arquivo (logs/app.log) e no console."""
    nivel = getattr(logging, app.config["LOG_LEVEL"], logging.INFO)
    formato = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s (%(module)s:%(lineno)d): %(message)s"
    )

    caminho = Path(app.config["LOG_FILE"])
    caminho.parent.mkdir(parents=True, exist_ok=True)

    arquivo = RotatingFileHandler(caminho, maxBytes=1_000_000, backupCount=5, encoding="utf-8")
    arquivo.setFormatter(formato)
    arquivo.setLevel(nivel)

    console = logging.StreamHandler()
    console.setFormatter(formato)
    console.setLevel(nivel)

    for antigo in list(app.logger.handlers):
        antigo.close()
        app.logger.removeHandler(antigo)
    app.logger.addHandler(arquivo)
    app.logger.addHandler(console)
    app.logger.setLevel(nivel)
    app.logger.propagate = False


def registrar_hooks(app):
    """Registra cada requisição no log (nível DEBUG) e os erros (WARNING/ERROR)."""

    @app.before_request
    def inicio_requisicao():
        g.inicio = time.perf_counter()

    @app.after_request
    def fim_requisicao(resposta):
        if request.endpoint != "static":
            duracao = (time.perf_counter() - g.get("inicio", time.perf_counter())) * 1000
            usuario = current_user.email if current_user.is_authenticated else "anônimo"
            app.logger.debug(
                "%s %s -> %s (%.1f ms) usuário=%s",
                request.method, request.path, resposta.status_code, duracao, usuario,
            )
        return resposta

    @app.errorhandler(CSRFError)
    def csrf_invalido(erro):
        app.logger.warning("Token CSRF inválido em %s: %s", request.path, erro.description)
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify(ok=False, mensagem="Sua sessão expirou. Recarregue a página."), 400
        flash("Sua sessão expirou. Tente novamente.", "warning")
        return redirect(request.referrer or url_for("main.index"))

    @app.errorhandler(403)
    def proibido(erro):
        app.logger.warning("403 em %s", request.path)
        return render_template("erro.html", codigo=403,
                               mensagem="Você não tem permissão para acessar esta página."), 403

    @app.errorhandler(404)
    def nao_encontrado(erro):
        app.logger.warning("404 em %s", request.path)
        return render_template("erro.html", codigo=404,
                               mensagem="A página que você procurou não existe."), 404

    @app.errorhandler(500)
    def erro_interno(erro):
        app.logger.exception("Erro 500 em %s", request.path)
        return render_template("erro.html", codigo=500,
                               mensagem="Algo deu errado do nosso lado. Tente novamente."), 500


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    configurar_log(app)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)

    from .routes.auth import bp as auth_bp
    from .routes.fichas import bp as fichas_bp
    from .routes.main import bp as main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(fichas_bp)

    registrar_hooks(app)

    from . import seed
    seed.registrar_comandos(app)

    # Cria as tabelas e carrega os dados do livro na primeira execução
    with app.app_context():
        db.create_all()
        seed.popular_se_vazio()

    app.logger.info("Aplicação iniciada (banco: %s)", app.config["SQLALCHEMY_DATABASE_URI"])
    return app
