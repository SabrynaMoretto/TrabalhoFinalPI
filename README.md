# API de Filmes

Trabalho final de Programação para Internet (UENP – Campus Luiz Meneghel).

**Tema:** catálogo de filmes. A API cadastra filmes (título, diretor, ano, gênero e
se já foram assistidos) e uma página web, servida pelo próprio Django, consome essa
API com `fetch`, sem recarregar a página. Feito só com Django (`JsonResponse`),
seguindo a apostila "Criando e consumindo uma API com Django".

## Como rodar

1. `python -m venv venv`
2. `venv\Scripts\activate` (Linux/macOS: `source venv/bin/activate`)
3. `pip install -r requirements.txt`
4. `python manage.py migrate`
5. `python manage.py runserver`

Depois acesse:

- Página que consome a API: http://127.0.0.1:8000/
- API: http://127.0.0.1:8000/api/filmes/
- Admin: http://127.0.0.1:8000/admin/

## Admin

Usuário: `admin`
Senha: `admin12345` (senha de teste, só para este trabalho)

## Dados de teste

Os registros de teste (5 filmes) estão no arquivo **`db.sqlite3`**, enviado junto
com o repositório. Por isso, depois do `migrate` os filmes já aparecem na página e no
admin. Nenhum `dados.json` foi usado.

## Model

`Filme` (`filmes/models.py`):

| Campo     | Tipo           | Obrigatório no POST | Observação                 |
|-----------|----------------|---------------------|----------------------------|
| titulo    | CharField(200) | sim                 |                            |
| diretor   | CharField(100) | sim                 |                            |
| ano       | IntegerField   | sim                 | inteiro entre 1888 e 2100  |
| genero    | CharField(50)  | sim                 |                            |
| assistido | BooleanField   | não                 | padrão: `false`            |

## Rotas da API

| Método | URL               | Descrição          | Respostas          |
|--------|-------------------|--------------------|--------------------|
| GET    | /api/filmes/      | Lista os filmes    | 200                |
| POST   | /api/filmes/      | Cadastra um filme  | 201, 400           |
| GET    | /api/filmes/<id>/ | Busca um filme     | 200, 404           |
| PUT    | /api/filmes/<id>/ | Altera um filme    | 200, 400, 404      |
| DELETE | /api/filmes/<id>/ | Exclui um filme    | 204, 404           |

Outros métodos nessas URLs respondem `405`. Erros vêm em JSON, por exemplo
`{"erro": "O campo diretor é obrigatório."}` ou `{"erro": "Filme não encontrado."}`.
No `PUT` basta enviar os campos que se quer alterar (ex.: `{"assistido": true}`).

Exemplo de teste pelo console do navegador (em http://127.0.0.1:8000/api/filmes/):

```js
const r = await fetch("/api/filmes/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ titulo: "Parasita", diretor: "Bong Joon-ho", ano: 2019, genero: "Suspense" })
});
console.log(r.status, await r.json());   // 201 {...}
```

## Testes automáticos

```
python manage.py test
```

## Organização do código

```
config/                       configurações e urls do projeto
filmes/models.py              model Filme
filmes/admin.py               registro do model no admin
filmes/views.py               views da API (JSON) e da página
filmes/urls.py                rotas: /, /api/filmes/, /api/filmes/<id>/
filmes/templates/filmes/      página HTML (index.html)
filmes/static/filmes/         style.css (visual) e app.js (fetch na API)
filmes/tests.py               testes das rotas e dos códigos de status
```
