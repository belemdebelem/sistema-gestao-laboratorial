from django.urls import path

from . import views

app_name = "inventario"

urlpatterns = [
    path("", views.index, name="index"),
    path("entrada/", views.entrada, name="entrada"),
    path("saida/", views.saida, name="saida"),
    path("responsaveis/", views.responsaveis, name="responsaveis"),
]
