import json

from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

from .models import Filme

CAMPOS_OBRIGATORIOS = ["titulo", "diretor", "ano", "genero"]
CAMPOS_TEXTO = {"titulo": 200, "diretor": 100, "genero": 50}
ANO_MINIMO = 1888  # ano do primeiro filme conhecido
ANO_MAXIMO = 2100


def filme_para_dict(filme):
    return {
        "id": filme.id,
        "titulo": filme.titulo,
        "diretor": filme.diretor,
        "ano": filme.ano,
        "genero": filme.genero,
        "assistido": filme.assistido,
    }


def ler_json(request):
    """Devolve (dados, None) se o corpo for um objeto JSON, ou (None, erro)."""
    try:
        dados = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, JsonResponse({"erro": "JSON inválido."}, status=400)
    if not isinstance(dados, dict):
        return None, JsonResponse(
            {"erro": "O corpo deve ser um objeto JSON."}, status=400
        )
    return dados, None


def validar_campos(dados):
    """Valida os campos presentes em `dados`. Devolve uma mensagem de erro
    (str) ou None se estiver tudo certo."""
    for campo, tamanho in CAMPOS_TEXTO.items():
        if campo in dados:
            valor = dados[campo]
            if not isinstance(valor, str) or not valor.strip():
                return f"O campo {campo} é obrigatório."
            if len(valor.strip()) > tamanho:
                return f"O campo {campo} aceita no máximo {tamanho} caracteres."

    if "ano" in dados:
        ano = dados["ano"]
        if isinstance(ano, bool) or not isinstance(ano, int):
            return "O campo ano deve ser um número inteiro."
        if not ANO_MINIMO <= ano <= ANO_MAXIMO:
            return f"O campo ano deve estar entre {ANO_MINIMO} e {ANO_MAXIMO}."

    if "assistido" in dados and not isinstance(dados["assistido"], bool):
        return "O campo assistido deve ser true ou false."

    return None


@csrf_exempt
def filmes(request):
    if request.method == "GET":
        lista = []
        for filme in Filme.objects.all().order_by("titulo"):
            lista.append(filme_para_dict(filme))
        return JsonResponse({"filmes": lista})

    if request.method == "POST":
        dados, erro = ler_json(request)
        if erro:
            return erro

        for campo in CAMPOS_OBRIGATORIOS:
            valor = dados.get(campo)
            if valor is None or (isinstance(valor, str) and not valor.strip()):
                return JsonResponse(
                    {"erro": f"O campo {campo} é obrigatório."}, status=400
                )

        mensagem = validar_campos(dados)
        if mensagem:
            return JsonResponse({"erro": mensagem}, status=400)

        filme = Filme.objects.create(
            titulo=dados["titulo"].strip(),
            diretor=dados["diretor"].strip(),
            ano=dados["ano"],
            genero=dados["genero"].strip(),
            assistido=dados.get("assistido", False),
        )
        return JsonResponse(filme_para_dict(filme), status=201)

    return JsonResponse({"erro": "Método não permitido."}, status=405)


@csrf_exempt
def filme_detalhe(request, id):
    try:
        filme = Filme.objects.get(id=id)
    except Filme.DoesNotExist:
        return JsonResponse({"erro": "Filme não encontrado."}, status=404)

    if request.method == "GET":
        return JsonResponse(filme_para_dict(filme))

    if request.method == "PUT":
        dados, erro = ler_json(request)
        if erro:
            return erro

        mensagem = validar_campos(dados)
        if mensagem:
            return JsonResponse({"erro": mensagem}, status=400)

        filme.titulo = dados.get("titulo", filme.titulo).strip()
        filme.diretor = dados.get("diretor", filme.diretor).strip()
        filme.ano = dados.get("ano", filme.ano)
        filme.genero = dados.get("genero", filme.genero).strip()
        filme.assistido = dados.get("assistido", filme.assistido)
        filme.save()
        return JsonResponse(filme_para_dict(filme))

    if request.method == "DELETE":
        filme.delete()
        return HttpResponse(status=204)

    return JsonResponse({"erro": "Método não permitido."}, status=405)


def pagina(request):
    return render(request, "filmes/index.html")
