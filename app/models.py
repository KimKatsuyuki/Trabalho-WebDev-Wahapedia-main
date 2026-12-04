"""Models (tabelas) da aplicação, mapeados com SQLAlchemy."""
from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db, login_manager


def agora():
    return datetime.now(timezone.utc)


# --------------------------------------------------------------------------
# Usuário (cadastro / identificação)
# --------------------------------------------------------------------------
class Usuario(UserMixin, db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    senha_hash = db.Column(db.String(256), nullable=False)
    criado_em = db.Column(db.DateTime(timezone=True), default=agora)

    personagens = db.relationship(
        "Personagem", back_populates="usuario", cascade="all, delete-orphan",
        order_by="Personagem.atualizado_em.desc()",
    )

    def definir_senha(self, senha):
        self.senha_hash = generate_password_hash(senha)

    def verificar_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)

    def __repr__(self):
        return f"<Usuario {self.email}>"


@login_manager.user_loader
def carregar_usuario(usuario_id):
    return db.session.get(Usuario, int(usuario_id))


# --------------------------------------------------------------------------
# Conteúdo do livro (populado a partir de app/data/*.json)
# --------------------------------------------------------------------------
class Classe(db.Model):
    __tablename__ = "classes"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(40), unique=True, nullable=False)
    nome = db.Column(db.String(60), nullable=False)
    resumo = db.Column(db.String(255))
    dominios = db.Column(db.String(80))
    evasao = db.Column(db.Integer, nullable=False)
    pontos_vida = db.Column(db.Integer, nullable=False)
    itens = db.Column(db.String(255))
    habilidade_esperanca = db.Column(db.Text)  # HTML vindo do conteúdo do site
    imagem = db.Column(db.String(120))

    subclasses = db.relationship("Subclasse", back_populates="classe",
                                 cascade="all, delete-orphan", order_by="Subclasse.id")

    def para_dict(self):
        return {
            "id": self.id, "slug": self.slug, "nome": self.nome,
            "dominios": self.dominios, "evasao": self.evasao,
            "pontos_vida": self.pontos_vida, "itens": self.itens,
            "habilidade_esperanca": self.habilidade_esperanca,
            "subclasses": [s.para_dict() for s in self.subclasses],
        }

    def __repr__(self):
        return f"<Classe {self.nome}>"


class Subclasse(db.Model):
    __tablename__ = "subclasses"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), nullable=False)
    atributo_conjuracao = db.Column(db.String(30))
    classe_id = db.Column(db.Integer, db.ForeignKey("classes.id"), nullable=False)

    classe = db.relationship("Classe", back_populates="subclasses")

    def para_dict(self):
        return {"id": self.id, "nome": self.nome,
                "atributo_conjuracao": self.atributo_conjuracao}


class Ancestralidade(db.Model):
    __tablename__ = "ancestralidades"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(40), unique=True, nullable=False)
    nome = db.Column(db.String(60), nullable=False)
    # Lista de {"nome": ..., "html": ...}
    habilidades = db.Column(db.JSON, default=list)

    def para_dict(self):
        return {"id": self.id, "slug": self.slug, "nome": self.nome,
                "habilidades": self.habilidades}


class Comunidade(db.Model):
    __tablename__ = "comunidades"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(40), unique=True, nullable=False)
    nome = db.Column(db.String(60), nullable=False)
    habilidade_nome = db.Column(db.String(80))
    habilidade_html = db.Column(db.Text)

    def para_dict(self):
        return {"id": self.id, "slug": self.slug, "nome": self.nome,
                "habilidade_nome": self.habilidade_nome,
                "habilidade_html": self.habilidade_html}


# --------------------------------------------------------------------------
# Ficha de personagem
# --------------------------------------------------------------------------
ATRIBUTOS = [
    ("agilidade", "Agilidade", "Correr, Saltar, Manobrar"),
    ("forca", "Força", "Erguer, Esmagar, Agarrar"),
    ("acuidade", "Acuidade", "Controlar, Esconder, Mexer"),
    ("instinto", "Instinto", "Perceber, Sentir, Navegar"),
    ("presenca", "Presença", "Encantar, Atuar, Enganar"),
    ("conhecimento", "Conhecimento", "Lembrar, Analisar, Compreender"),
]


class Personagem(db.Model):
    __tablename__ = "personagens"

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False, index=True)

    # Identificação
    nome = db.Column(db.String(80), nullable=False)
    pronomes = db.Column(db.String(30))
    nivel = db.Column(db.Integer, default=1, nullable=False)
    classe_id = db.Column(db.Integer, db.ForeignKey("classes.id"), nullable=False)
    subclasse_id = db.Column(db.Integer, db.ForeignKey("subclasses.id"))
    ancestralidade_id = db.Column(db.Integer, db.ForeignKey("ancestralidades.id"), nullable=False)
    comunidade_id = db.Column(db.Integer, db.ForeignKey("comunidades.id"), nullable=False)

    # Atributos
    agilidade = db.Column(db.Integer, default=0, nullable=False)
    forca = db.Column(db.Integer, default=0, nullable=False)
    acuidade = db.Column(db.Integer, default=0, nullable=False)
    instinto = db.Column(db.Integer, default=0, nullable=False)
    presenca = db.Column(db.Integer, default=0, nullable=False)
    conhecimento = db.Column(db.Integer, default=0, nullable=False)

    # Defesa
    evasao = db.Column(db.Integer, default=10, nullable=False)
    armadura = db.Column(db.Integer, default=0, nullable=False)          # pontuação de armadura
    armadura_marcada = db.Column(db.Integer, default=0, nullable=False)
    limiar_moderado = db.Column(db.Integer, default=6, nullable=False)
    limiar_grave = db.Column(db.Integer, default=12, nullable=False)
    proficiencia = db.Column(db.Integer, default=1, nullable=False)

    # Marcadores
    pv_maximo = db.Column(db.Integer, default=6, nullable=False)
    pv_marcados = db.Column(db.Integer, default=0, nullable=False)
    fadiga_maxima = db.Column(db.Integer, default=6, nullable=False)
    fadiga_marcada = db.Column(db.Integer, default=0, nullable=False)
    esperanca = db.Column(db.Integer, default=2, nullable=False)

    # Texto livre
    experiencias = db.Column(db.Text, default="")
    armas = db.Column(db.Text, default="")
    inventario = db.Column(db.Text, default="")
    ouro = db.Column(db.Integer, default=0, nullable=False)
    anotacoes = db.Column(db.Text, default="")

    criado_em = db.Column(db.DateTime(timezone=True), default=agora)
    atualizado_em = db.Column(db.DateTime(timezone=True), default=agora, onupdate=agora)

    usuario = db.relationship("Usuario", back_populates="personagens")
    classe = db.relationship("Classe")
    subclasse = db.relationship("Subclasse")
    ancestralidade = db.relationship("Ancestralidade")
    comunidade = db.relationship("Comunidade")

    def aplicar_padroes_da_classe(self):
        """Usa a evasão e os PV iniciais da classe escolhida."""
        if self.classe:
            self.evasao = self.classe.evasao
            self.pv_maximo = self.classe.pontos_vida

    def __repr__(self):
        return f"<Personagem {self.nome}>"
