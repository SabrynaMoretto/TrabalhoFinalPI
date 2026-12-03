from django.urls import path

from . import views

urlpatterns = [
    path("", views.pagina),
    path("api/filmes/", views.filmes),
    path("api/filmes/<int:id>/", views.filme_detalhe),
]
