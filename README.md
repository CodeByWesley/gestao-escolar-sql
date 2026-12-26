# Gestão Escolar — SQL

Sistema web de gestão escolar com backend em **Flask**, banco de dados relacional **MySQL 8.0** (via Docker) e frontend server-side com **Jinja2 + Bootstrap 5**. Projeto de estudo focado em modelagem relacional, integridade referencial e desenvolvimento full-stack.

## Funcionalidades

- **Dashboard** — contadores de alunos, turmas e matrículas, situação das matrículas com barras de progresso e últimas matrículas
- **Alunos** — listagem com busca por nome/ID e cadastro completo (dados pessoais, endereço, contato)
- **Turmas** — listagem com ocupação de vagas, detalhe da turma e matrícula de alunos
- **Boletim** — notas por avaliação, média calculada, status (Aprovado / Recuperação / Reprovado) e lançamento/atualização de notas
- **Tema claro/escuro** — alternância persistida em `localStorage`
- **Healthcheck** — endpoint `/health` que valida a conexão com o banco

## Tecnologias

| Camada | Tecnologia |
| :--- | :--- |
| Linguagem | Python 3 |
| Framework web | Flask |
| ORM / Banco | SQLAlchemy + PyMySQL |
| Banco de dados | MySQL 8.0 |
| Containerização | Docker + Docker Compose |
| Templates | Jinja2 |
| Frontend | Bootstrap 5.3 (CDN), Bootstrap Icons |
| Configuração | python-dotenv (`.env`) |

## Estrutura do projeto

```text
gestao-escolar-sql/
├── .env.example            # Modelo das variáveis de ambiente
├── .gitignore
├── .dockerignore
├── Dockerfile              # Imagem de produção (python:3.12-slim + gunicorn)
├── Procfile                # Start command para plataformas com buildpacks
├── docker-compose.yml      # MySQL 8.0 + scripts de inicialização (dev local)
├── requirements.txt        # Dependências Python
├── README.md
├── database/
│   ├── 01_schema.sql       # DDL — tabelas, índices e chaves estrangeiras
│   ├── 02_seed.sql         # Dados fictícios para testes
│   └── 03_queries.sql      # Consultas analíticas (JOINs, GROUP BY, CTEs)
└── app/
    ├── __init__.py
    ├── app.py              # Rotas Flask
    ├── database.py         # Engine/sessão SQLAlchemy
    ├── static/style.css    # Estilos próprios do tema
    └── templates/          # Páginas Jinja2 + macros compartilhadas
```

## Modelo de dados

O schema relacional (`database/01_schema.sql`) implementa as entidades:

- **alunos** — cadastro de estudantes (e-mail e CPF únicos)
- **cursos** — catálogo de cursos com carga horária e nível
- **turmas** — turmas vinculadas a cursos, salas e professores
- **matriculas** — relacionamento N:N entre alunos e turmas (chave única aluno+turma)
- **avaliacoes** — provas, trabalhos e atividades por turma
- **notas** — notas por avaliação/matrícula (chave única avaliação+matrícula)
- **salas**, **funcionarios**, **usuarios** — suporte à estrutura escolar

## Como executar

### 1. Subir o banco de dados

```bash
docker compose up -d
```

O MySQL 8.0 sobe na porta **3307** e executa automaticamente `01_schema.sql`, `02_seed.sql` e `03_queries.sql` na primeira inicialização (volume `mysql_data`).

### 2. Configurar o ambiente Python

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Variáveis de ambiente

```bash
cp .env.example .env
```

Ajuste `DATABASE_URL` no `.env` conforme necessário (o padrão já aponta para o Docker: `localhost:3307`).

### 4. Rodar a aplicação

```bash
python -m app.app
```

Acesse **http://localhost:5000** — verifique a conexão em `/health`.

> Para desenvolvimento com auto-reload, defina `FLASK_DEBUG=1` no `.env` antes de rodar `python -m app.app`.

## Variáveis de ambiente

| Variável | Obrigatória | Descrição |
| :--- | :--- | :--- |
| `DATABASE_URL` | Sim (produção) | URL SQLAlchemy do MySQL, ex.: `mysql+pymysql://user:pass@host:3306/db`. O prefixo `mysql://` também é aceito (convertido automaticamente) e `charset=utf8mb4` é adicionado se ausente |
| `SECRET_KEY` | Sim (produção) | Chave secreta do Flask para sessões/flash messages |
| `FLASK_DEBUG` / `DEBUG` | Não | `1` ou `true` habilita o modo debug apenas em dev local |
| `PORT` | Não | Porta HTTP (o Gunicorn usa `${PORT:-5000}` automaticamente) |

## Deploy em produção

O projeto está pronto para deploy em plataformas como **Railway**, **Render** ou **Heroku**:

- **`Dockerfile`** — imagem `python:3.12-slim` que instala `requirements.txt` e sobe o app via Gunicorn em `0.0.0.0:${PORT:-5000}`
- **`Procfile`** — `web: gunicorn --bind 0.0.0.0:${PORT:-5000} app.app:app` (buildpacks)
- **`.dockerignore`** — exclui `.venv`, `.env`, `.git`, caches e artefatos do build

### Passos típicos (Railway/Render)

1. Conecte o repositório GitHub à plataforma.
2. Configure as variáveis de ambiente no painel:
   - `DATABASE_URL` — string de conexão do MySQL gerenciada (ou a URL do container `docker-compose` se usar MySQL próprio)
   - `SECRET_KEY` — valor aleatório forte
   - `FLASK_DEBUG` — **não** definir (ou `0`) em produção
3. A plataforma detecta o `Dockerfile` (ou usa o `Procfile`) e faz o deploy.

> O `docker-compose.yml` é destinado apenas ao **ambiente local de desenvolvimento** — em produção use um MySQL gerenciado ou um serviço MySQL da própria plataforma.

## Rotas

| Método | Rota | Descrição |
| :--- | :--- | :--- |
| GET | `/` | Dashboard com indicadores |
| GET/POST | `/alunos` | Listagem/busca e cadastro de alunos |
| GET | `/turmas` | Listagem de turmas e ocupação |
| GET/POST | `/turmas/<id>` | Detalhe da turma e novas matrículas |
| GET | `/boletim` | Seletor de alunos |
| GET | `/alunos/<id>/boletim` | Boletins do aluno por turma |
| GET/POST | `/matriculas/<id>/boletim` | Notas, média e lançamento de avaliações |
| GET | `/health` | Healthcheck da conexão com o banco |

## Consultas SQL

`database/03_queries.sql` contém exemplos de consultas analíticas sobre o schema: JOINs entre alunos/turmas/cursos, `GROUP BY` com agregações, CTEs, window functions (`RANK()`) e distribuição de notas por tipo de avaliação.
