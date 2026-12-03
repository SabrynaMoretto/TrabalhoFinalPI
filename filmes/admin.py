from django.contrib import admin

from .models import Filme


@admin.register(Filme)
class FilmeAdmin(admin.ModelAdmin):
    list_display = ("titulo", "diretor", "ano", "genero", "assistido")
    list_filter = ("assistido", "genero")
    search_fields = ("titulo", "diretor")
