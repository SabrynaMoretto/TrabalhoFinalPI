import json

from django.test import TestCase

from .models import Filme

JSON = "application/json"


class ApiFilmesTests(TestCase):
    def setUp(self):
        self.filme = Filme.objects.create(
            titulo="Cidade de Deus",
            diretor="Fernando Meirelles",
            ano=2002,
            genero="Drama",
        )
        self.url_detalhe = f"/api/filmes/{self.filme.id}/"

    # GET lista / pagina
    def test_listar_200(self):
        r = self.client.get("/api/filmes/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Content-Type"], "application/json")
        self.assertEqual(len(r.json()["filmes"]), 1)

    def test_pagina_inicial(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    # POST
    def test_criar_201(self):
        dados = {"titulo": "Pulp Fiction", "diretor": "Quentin Tarantino",
                 "ano": 1994, "genero": "Crime"}
        r = self.client.post("/api/filmes/", dados, content_type=JSON)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()["assistido"], False)
        self.assertEqual(Filme.objects.count(), 2)

    def test_criar_sem_campo_400(self):
        for campo in ["titulo", "diretor", "ano", "genero"]:
            dados = {"titulo": "X", "diretor": "Y", "ano": 2000, "genero": "Z"}
            del dados[campo]
            r = self.client.post("/api/filmes/", dados, content_type=JSON)
            self.assertEqual(r.status_code, 400, campo)
            self.assertIn(campo, r.json()["erro"])

    def test_criar_campo_vazio_400(self):
        dados = {"titulo": "  ", "diretor": "Y", "ano": 2000, "genero": "Z"}
        r = self.client.post("/api/filmes/", dados, content_type=JSON)
        self.assertEqual(r.status_code, 400)

    def test_criar_ano_texto_400(self):
        dados = {"titulo": "X", "diretor": "Y", "ano": "abc", "genero": "Z"}
        r = self.client.post("/api/filmes/", dados, content_type=JSON)
        self.assertEqual(r.status_code, 400)

    def test_criar_json_invalido_400(self):
        r = self.client.post("/api/filmes/", "{nao e json", content_type=JSON)
        self.assertEqual(r.status_code, 400)
        r = self.client.post("/api/filmes/", "[1, 2]", content_type=JSON)
        self.assertEqual(r.status_code, 400)

    def test_metodo_nao_permitido_405(self):
        self.assertEqual(self.client.delete("/api/filmes/").status_code, 405)

    # GET detalhe
    def test_buscar_200(self):
        r = self.client.get(self.url_detalhe)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["titulo"], "Cidade de Deus")

    def test_buscar_inexistente_404(self):
        r = self.client.get("/api/filmes/999/")
        self.assertEqual(r.status_code, 404)
        self.assertIn("erro", r.json())

    # PUT
    def test_alterar_200(self):
        r = self.client.put(self.url_detalhe, {"assistido": True}, content_type=JSON)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["assistido"])
        self.assertEqual(r.json()["titulo"], "Cidade de Deus")
        self.filme.refresh_from_db()
        self.assertTrue(self.filme.assistido)

    def test_alterar_invalido_400(self):
        for corpo in [{"titulo": ""}, {"ano": "abc"}, {"assistido": "sim"}]:
            r = self.client.put(self.url_detalhe, corpo, content_type=JSON)
            self.assertEqual(r.status_code, 400, corpo)
        r = self.client.put(self.url_detalhe, "{x", content_type=JSON)
        self.assertEqual(r.status_code, 400)

    def test_alterar_inexistente_404(self):
        r = self.client.put("/api/filmes/999/", {"ano": 2000}, content_type=JSON)
        self.assertEqual(r.status_code, 404)

    # DELETE
    def test_excluir_204_e_depois_404(self):
        r = self.client.delete(self.url_detalhe)
        self.assertEqual(r.status_code, 204)
        self.assertEqual(r.content, b"")
        self.assertEqual(self.client.delete(self.url_detalhe).status_code, 404)
