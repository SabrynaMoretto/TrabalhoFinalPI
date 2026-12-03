from django.db import models


class Filme(models.Model):
    titulo = models.CharField(max_length=200)
    diretor = models.CharField(max_length=100)
    ano = models.IntegerField()
    genero = models.CharField(max_length=50)
    assistido = models.BooleanField(default=False)

    def __str__(self):
        return self.titulo
