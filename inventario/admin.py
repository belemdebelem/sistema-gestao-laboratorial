from django.contrib import admin

from .models import MovimentacaoSaida, Responsavel, Substancia


@admin.register(Responsavel)
class ResponsavelAdmin(admin.ModelAdmin):
    list_display = ("nome", "coordenacao")
    list_filter = ("coordenacao",)
    search_fields = ("nome",)


@admin.register(Substancia)
class SubstanciaAdmin(admin.ModelAdmin):
    list_display = (
        "reagente",
        "fispq",
        "armario_estante",
        "coordenacao",
        "unidade",
        "validade",
        "quantidade",
        "controlador",
    )
    list_filter = ("coordenacao", "controlador")
    search_fields = ("reagente", "fispq", "armario_estante")


@admin.register(MovimentacaoSaida)
class MovimentacaoSaidaAdmin(admin.ModelAdmin):
    list_display = (
        "reagente",
        "requisitante",
        "quantidade",
        "coordenacao",
        "data_saida",
    )
    list_filter = ("coordenacao", "controlador")
    search_fields = ("reagente", "requisitante")
