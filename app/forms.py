"""Formulários (Flask-WTF / WTForms)."""
from flask_wtf import FlaskForm
from wtforms import (BooleanField, EmailField, IntegerField, PasswordField,
                     SelectField, StringField, SubmitField, TextAreaField)
from wtforms.validators import (DataRequired, Email, EqualTo, InputRequired, Length,
                                NumberRange, Optional, ValidationError)

from .extensions import db
from .models import Ancestralidade, Classe, Comunidade, Subclasse, Usuario


# --------------------------------------------------------------------------
# Cadastro e login (identificação do usuário)
# --------------------------------------------------------------------------
class CadastroForm(FlaskForm):
    nome = StringField("Nome", validators=[
        DataRequired("Informe seu nome."), Length(2, 80, "Use entre 2 e 80 caracteres.")])
    email = EmailField("E-mail", validators=[
        DataRequired("Informe seu e-mail."), Email("E-mail inválido."), Length(max=120)])
    senha = PasswordField("Senha", validators=[
        DataRequired("Crie uma senha."), Length(6, 128, "A senha precisa ter ao menos 6 caracteres.")])
    confirmar_senha = PasswordField("Confirme a senha", validators=[
        DataRequired("Repita a senha."), EqualTo("senha", "As senhas não são iguais.")])
    enviar = SubmitField("Criar conta")

    def validate_email(self, campo):
        if Usuario.query.filter_by(email=campo.data.strip().lower()).first():
            raise ValidationError("Já existe uma conta com este e-mail.")


class LoginForm(FlaskForm):
    email = EmailField("E-mail", validators=[
        DataRequired("Informe seu e-mail."), Email("E-mail inválido.")])
    senha = PasswordField("Senha", validators=[DataRequired("Informe sua senha.")])
    lembrar = BooleanField("Manter conectado")
    enviar = SubmitField("Entrar")


# --------------------------------------------------------------------------
# Personagem
# --------------------------------------------------------------------------
class PersonagemForm(FlaskForm):
    """Identificação do personagem (usado para criar uma ficha nova)."""
    nome = StringField("Nome do personagem", validators=[
        DataRequired("Dê um nome ao personagem."), Length(max=80)])
    pronomes = StringField("Pronomes", validators=[Optional(), Length(max=30)])
    nivel = IntegerField("Nível", default=1, validators=[
        DataRequired("Informe o nível."), NumberRange(1, 10, "O nível vai de 1 a 10.")])
    classe_id = SelectField("Classe", coerce=int)
    subclasse_id = SelectField("Subclasse", coerce=int)
    ancestralidade_id = SelectField("Ancestralidade", coerce=int)
    comunidade_id = SelectField("Comunidade", coerce=int)
    enviar = SubmitField("Criar ficha")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        classes = Classe.query.order_by(Classe.nome).all()
        self.classe_id.choices = [(c.id, c.nome) for c in classes]
        # Subclasses agrupadas por classe (<optgroup>); o JS filtra pela classe escolhida
        self.subclasse_id.choices = {
            c.nome: [(s.id, s.nome) for s in c.subclasses] for c in classes
        }
        self.ancestralidade_id.choices = [
            (a.id, a.nome) for a in Ancestralidade.query.order_by(Ancestralidade.nome)]
        self.comunidade_id.choices = [
            (c.id, c.nome) for c in Comunidade.query.order_by(Comunidade.nome)]

    def validate_subclasse_id(self, campo):
        subclasse = db.session.get(Subclasse, campo.data) if campo.data else None
        if subclasse is None or subclasse.classe_id != self.classe_id.data:
            raise ValidationError("Escolha uma subclasse da classe selecionada.")


def _inteiro(rotulo, minimo, maximo, padrao=0):
    return IntegerField(rotulo, default=padrao, validators=[
        InputRequired(f"Informe {rotulo.lower()}."),
        NumberRange(minimo, maximo, f"{rotulo}: use um valor entre {minimo} e {maximo}."),
    ])


class FichaForm(PersonagemForm):
    """Ficha completa: identificação + atributos, defesa, marcadores e anotações."""
    agilidade = _inteiro("Agilidade", -5, 9)
    forca = _inteiro("Força", -5, 9)
    acuidade = _inteiro("Acuidade", -5, 9)
    instinto = _inteiro("Instinto", -5, 9)
    presenca = _inteiro("Presença", -5, 9)
    conhecimento = _inteiro("Conhecimento", -5, 9)

    evasao = _inteiro("Evasão", 0, 30, 10)
    armadura = _inteiro("Armadura", 0, 12)
    armadura_marcada = _inteiro("Armadura marcada", 0, 12)
    limiar_moderado = _inteiro("Limiar moderado", 0, 99, 6)
    limiar_grave = _inteiro("Limiar grave", 0, 99, 12)
    proficiencia = _inteiro("Proficiência", 1, 6, 1)

    pv_maximo = _inteiro("PV máximo", 1, 12, 6)
    pv_marcados = _inteiro("PV marcados", 0, 12)
    fadiga_maxima = _inteiro("Fadiga máxima", 1, 12, 6)
    fadiga_marcada = _inteiro("Fadiga marcada", 0, 12)
    esperanca = _inteiro("Esperança", 0, 6, 2)

    experiencias = TextAreaField("Experiências", validators=[Optional(), Length(max=2000)])
    armas = TextAreaField("Armas", validators=[Optional(), Length(max=2000)])
    inventario = TextAreaField("Inventário", validators=[Optional(), Length(max=4000)])
    ouro = _inteiro("Ouro", 0, 9999)
    anotacoes = TextAreaField("História e anotações", validators=[Optional(), Length(max=8000)])

    enviar = SubmitField("Salvar ficha")

    def validate_pv_marcados(self, campo):
        if (campo.data or 0) > (self.pv_maximo.data or 0):
            raise ValidationError("PV marcados não podem passar do máximo.")

    def validate_fadiga_marcada(self, campo):
        if (campo.data or 0) > (self.fadiga_maxima.data or 0):
            raise ValidationError("Fadiga marcada não pode passar do máximo.")

    def validate_armadura_marcada(self, campo):
        if (campo.data or 0) > (self.armadura.data or 0):
            raise ValidationError("Armadura marcada não pode passar da pontuação de armadura.")

    def validate_limiar_grave(self, campo):
        if (campo.data or 0) < (self.limiar_moderado.data or 0):
            raise ValidationError("O limiar grave deve ser maior que o moderado.")


class ConfirmacaoForm(FlaskForm):
    """Formulário vazio, só com o token CSRF (usado para excluir uma ficha)."""
    enviar = SubmitField("Confirmar")
