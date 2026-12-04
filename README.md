# Daggerheart · Aplicação Web (Trabalho 2)

Versão dinâmica, em **Flask**, do site sobre o RPG Daggerheart apresentado no Trabalho 1.
Além do conteúdo do livro (regras, classes, ancestralidades, comunidades e domínios), a aplicação
agora tem **cadastro de usuários** e uma **ficha de personagem interativa** que pode ser salva na conta.

Todo o conteúdo do Trabalho 1 foi incorporado à aplicação (templates Jinja2, banco de dados e `app/static`).

---

## 1. Preâmbulo

**Grupo:** INTRODUÇÃO DEV WEB

| Componente | RA | GitHub |
|---|---|---|
| _[Nome 1]_ | _[RA]_ | _[@usuario]_ |
| _[Nome 2]_ | _[RA]_ | _[@usuario]_ |
| _[Nome 3]_ | _[RA]_ | _[@usuario]_ |

---

## 2. Requisitos do trabalho

| Requisito | Mínimo | Nesta aplicação |
|---|---|---|
| Rotas | 5 | 15 rotas em 3 blueprints (`main`, `auth`, `fichas`) |
| Models | 3 | 6 models: `Usuario`, `Classe`, `Subclasse`, `Ancestralidade`, `Comunidade`, `Personagem` |
| Forms | 2 | 5 forms: `CadastroForm`, `LoginForm`, `PersonagemForm`, `FichaForm`, `ConfirmacaoForm` |
| Log para debug | sim | `logs/app.log` com rotação de arquivo, nível configurável no `.env` |

---

## 3. Organização da aplicação

```
Trabalho-WebDev-Wahapedia/
├── run.py                      # ponto de entrada: cria o app (usado também pelo WSGI do PythonAnywhere)
├── config.py                   # configurações lidas do .env (chave secreta, banco, log)
├── requirements.txt            # dependências Python
├── .env.example                # modelo do arquivo .env
├── .gitignore
├── README.md
├── app/
│   ├── __init__.py             # application factory: extensões, blueprints, log, páginas de erro
│   ├── extensions.py           # instâncias de SQLAlchemy, CSRFProtect e LoginManager
│   ├── models.py               # tabelas do banco
│   ├── forms.py                # formulários Flask-WTF
│   ├── seed.py                 # carga inicial do conteúdo do livro + comandos init-db / reset-db
│   ├── data/                   # conteúdo do livro em JSON (classes, ancestralidades, comunidades)
│   ├── routes/
│   │   ├── main.py             # páginas de conteúdo
│   │   ├── auth.py             # cadastro, login e logout
│   │   └── fichas.py           # listar, criar, abrir, salvar e excluir fichas
│   ├── templates/
│   │   ├── base.html           # layout comum: menu, mensagens, rodapé
│   │   ├── _macros.html        # macro que desenha campos de formulário com erros
│   │   ├── index.html, regras.html, dominios.html
│   │   ├── ancestralidades.html, comunidades.html   # geradas a partir do banco
│   │   ├── erro.html           # páginas 403, 404 e 500
│   │   ├── auth/               # cadastro.html, login.html
│   │   ├── classes/
│   │   │   ├── lista.html      # cards de todas as classes
│   │   │   ├── detalhe.html    # uma página para todas as classes (/classes/<slug>)
│   │   │   └── conteudo/       # texto das habilidades e subclasses de cada classe
│   │   └── fichas/
│   │       ├── lista.html      # "Minhas fichas"
│   │       ├── nova.html       # identificação do novo personagem
│   │       ├── ficha.html      # ficha interativa
│   │       ├── _componentes.html   # macros: contador (− / +) e trilha de marcadores
│   │       └── _modal_excluir.html # confirmação de exclusão
│   └── static/
│       ├── css/style.css       # estilos do Trabalho 1 (mantidos)
│       ├── css/app.css         # estilos novos (formulários, fichas, dados)
│       ├── js/script.js        # scripts comuns (modal de exclusão, mensagens)
│       ├── js/ficha.js         # toda a interatividade da ficha
│       └── img/                # ilustrações do Trabalho 1
├── instance/                   # criado em execução: banco SQLite (fora do Git)
└── logs/                       # criado em execução: app.log (fora do Git)
```

### 3.1 Rotas

| Método | URL | Função | Descrição |
|---|---|---|---|
| GET | `/` | `main.index` | Página inicial, com atalho para criar ficha |
| GET | `/regras` | `main.regras` | Regras gerais |
| GET | `/ancestralidades` | `main.ancestralidades` | Lista vinda do banco, com índice de atalhos |
| GET | `/comunidades` | `main.comunidades` | Lista vinda do banco, com índice de atalhos |
| GET | `/dominios` | `main.dominios` | Cartas de domínio |
| GET | `/classes` | `main.classes` | Cards de todas as classes |
| GET | `/classes/<slug>` | `main.classe` | Página de uma classe (dados do banco + texto do template) |
| GET, POST | `/cadastro` | `auth.cadastro` | Criação de conta |
| GET, POST | `/login` | `auth.login` | Entrada na conta |
| GET | `/logout` | `auth.logout` | Saída da conta |
| GET | `/fichas/` | `fichas.lista` | Fichas do usuário logado |
| GET, POST | `/fichas/nova` | `fichas.nova` | Identificação do novo personagem (`?classe=<id>` já seleciona a classe) |
| GET | `/fichas/<id>` | `fichas.ver` | Ficha interativa |
| POST | `/fichas/<id>/salvar` | `fichas.salvar` | Salva a ficha (responde JSON quando chamado pelo JavaScript) |
| POST | `/fichas/<id>/excluir` | `fichas.excluir` | Exclui a ficha |

As rotas de `/fichas` exigem login, e um usuário só consegue abrir, salvar ou excluir as próprias fichas
(tentativas em fichas de outra pessoa retornam 403 e ficam registradas no log).

### 3.2 Models

| Model | Tabela | Principais campos |
|---|---|---|
| `Usuario` | `usuarios` | nome, e-mail (único), hash da senha |
| `Classe` | `classes` | slug, nome, domínios, evasão e PV iniciais, itens, habilidade de Esperança |
| `Subclasse` | `subclasses` | nome, atributo de conjuração, classe |
| `Ancestralidade` | `ancestralidades` | slug, nome, habilidades (JSON) |
| `Comunidade` | `comunidades` | slug, nome, habilidade |
| `Personagem` | `personagens` | identificação, 6 atributos, defesa, limiares, PV, Fadiga, Esperança, armadura, equipamento, anotações |

Relacionamentos: um `Usuario` tem vários `Personagem`; uma `Classe` tem várias `Subclasse`;
cada `Personagem` aponta para uma `Classe`, uma `Subclasse`, uma `Ancestralidade` e uma `Comunidade`.

As tabelas de conteúdo do livro são preenchidas automaticamente na primeira execução a partir de `app/data/*.json`.

### 3.3 Formulários

| Form | Uso | Validações |
|---|---|---|
| `CadastroForm` | `/cadastro` | nome, e-mail válido e ainda não usado, senha com 6+ caracteres e confirmação igual |
| `LoginForm` | `/login` | e-mail e senha obrigatórios, opção "manter conectado" |
| `PersonagemForm` | `/fichas/nova` | nome, nível 1 a 10, subclasse precisa pertencer à classe escolhida |
| `FichaForm` | `/fichas/<id>/salvar` | herda o anterior + faixas de valores; PV/Fadiga/Armadura marcados não passam do máximo; limiar grave ≥ moderado |
| `ConfirmacaoForm` | exclusão | só o token CSRF |

Todos os formulários usam o token CSRF do Flask-WTF, inclusive o salvamento feito por JavaScript.

### 3.4 Log

Configurado em `app/__init__.py` (`configurar_log`). As mensagens vão para o console e para `logs/app.log`
(rotação a cada 1 MB, 5 arquivos guardados). O nível vem da variável `LOG_LEVEL` do `.env`.

| Nível | O que é registrado |
|---|---|
| DEBUG | cada requisição: método, caminho, status, tempo de resposta e usuário; erros de validação dos formulários |
| INFO | início da aplicação, carga do banco, cadastro, login, logout, ficha criada/salva/excluída |
| WARNING | falha de login (com IP), acesso a ficha de outro usuário, 403, 404, token CSRF inválido |
| ERROR | erros 500, com o traceback completo |

---

## 4. Como rodar localmente

Requer Python 3.10 ou superior.

```bash
# 1. ambiente virtual
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux / macOS

# 2. dependências
pip install -r requirements.txt

# 3. configuração
copy .env.example .env         # Windows   (Linux/macOS: cp .env.example .env)
# edite o .env e troque o SECRET_KEY

# 4. executar (o banco é criado e populado sozinho na primeira vez)
python run.py
```

Acesse <http://127.0.0.1:5000>.

Comandos úteis:

```bash
flask --app run init-db                    # cria as tabelas e carrega o conteúdo do livro
flask --app run reset-db                   # apaga TUDO (usuários e fichas) e recria
python -m unittest discover tests -v       # roda os testes
```