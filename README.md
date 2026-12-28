# blog-pessoal

Blog simples feito com **Django** e **SQLite**: lista de postagens, leitura, criação, edição e exclusão via views baseadas em classe, além do admin do Django para gerenciar o conteúdo.

## Tecnologias

- Python 3.10+ (testado com Python 3.14)
- Django 4.2+ (`requirements.txt`: `django>=4.2`; testado com Django 6.1.4)
- SQLite (`db.sqlite3`, criado pelas migrações e ignorado pelo Git)
- Templates Django + Bootstrap 5 via CDN

## Como rodar

Pré-requisitos: Python 3.10 ou superior. A partir da pasta do projeto:

```bash
python -m venv venv
```

Ative o ambiente virtual:

```bash
# Linux/macOS
source venv/bin/activate

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1
```

Instale as dependências, aplique as migrações e suba o servidor:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Acesse `http://127.0.0.1:8000/`. Se a porta 8000 estiver ocupada, use outra porta:

```bash
python manage.py runserver 8765
```

### Chave secreta

Não há chave fixa no código. Defina `DJANGO_SECRET_KEY` no ambiente para usar uma chave estável (obrigatório em produção):

```bash
# Linux/macOS
export DJANGO_SECRET_KEY="troque-por-uma-chave-forte"

# Windows (PowerShell)
$env:DJANGO_SECRET_KEY = "troque-por-uma-chave-forte"
```

Sem a variável, o projeto gera uma chave aleatória a cada inicialização — funciona para desenvolvimento, mas sessões e logins do admin não persistem entre reinícios.

### Acesso ao admin (opcional)

O modelo `Post` está registrado no admin com busca por título/conteúdo e filtro por data de publicação.

```bash
python manage.py createsuperuser
python manage.py runserver
```

Depois acesse `http://127.0.0.1:8000/admin/`.

## Rotas

| Método | Rota | Nome | Descrição |
|---|---|---|---|
| GET | `/` | `posts:list` | Lista os posts do mais recente para o mais antigo (`-published_at`) |
| GET | `/post/<pk>/` | `posts:detail` | Detalhe do post |
| GET/POST | `/post/new/` | `posts:create` | Formulário e criação de post |
| GET/POST | `/post/<pk>/edit/` | `posts:update` | Formulário e edição de post |
| GET/POST | `/post/<pk>/delete/` | `posts:delete` | Confirmação e exclusão de post |
| — | `/admin/` | admin do Django | Gestão de posts e usuários |

Os formulários enviam `title` e `content` (via `PostForm`); `published_at` é preenchido automaticamente com a data/hora atual e pode ser alterado pelo admin.

## Testes

```bash
python manage.py test
```

Resultado verificado neste ambiente: **13 testes, 0 falhas** (`posts/tests.py`), cobrindo `Post.__str__`, preenchimento automático de `published_at`, ordenação da lista, lista vazia, detalhe (incluindo 404), criação, criação inválida, edição, confirmação e exclusão de posts.

Verificações adicionais executadas: `python manage.py check` sem problemas e `python manage.py makemigrations --check --dry-run` sem migrações pendentes. Também foi feito smoke test do servidor em `http://127.0.0.1:8765` com driver de banco real: `/`, `/post/new/` e `/admin/login/` responderam HTTP 200.

## Estrutura

```text
manage.py
requirements.txt
config/                  # configurações do projeto Django (settings, urls, wsgi/asgi)
posts/
  models.py              # Post(title, content, published_at)
  forms.py               # PostForm (title, content)
  views.py               # List/Detail/Create/Update/Delete views
  urls.py                # rotas do app (namespace posts)
  admin.py               # registro do Post no admin
  migrations/            # migração inicial
  tests.py               # 13 testes de modelo e views
templates/
  base.html
  home.html
  post_detail.html
  post_form.html
  post_confirm_delete.html
```

## Observações

- O CRUD público não exige login; é um projeto de estudo/demonstração. Para produção, proteja as views de criação/edição/exclusão com autenticação e ajuste `DEBUG`, `ALLOWED_HOSTS` e banco conforme o ambiente.
- `db.sqlite3` não é versionado; crie o banco local com `python manage.py migrate`.
