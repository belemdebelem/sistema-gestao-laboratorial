from django import forms

from .models import Controlador, Coordenacao


class EntradaItemForm(forms.Form):
    reagente = forms.CharField(max_length=150, label="Reagente")
    fispq = forms.CharField(max_length=50, label="FISPQ")
    quantidade = forms.IntegerField(min_value=1, label="Quantidade")
    validade = forms.DateField(label="Validade")
    coordenacao = forms.ChoiceField(choices=Coordenacao.choices, label="Coordenação")
    controlador = forms.ChoiceField(choices=Controlador.choices, label="Controlador")
    armario_estante = forms.CharField(max_length=50, label="Armário/estante")
    unidade = forms.CharField(max_length=30, label="Unidade")


class SaidaItemForm(forms.Form):
    reagente = forms.CharField(max_length=150, label="Reagente")
    requisitante = forms.CharField(max_length=100, label="Requisitante")
    unidade = forms.CharField(max_length=30, label="Unidade")
    quantidade = forms.IntegerField(min_value=1, label="Quantidade")
    coordenacao = forms.ChoiceField(choices=Coordenacao.choices, label="Coordenação")
    controlador = forms.ChoiceField(choices=Controlador.choices, label="Controlador")
    data_saida = forms.DateField(label="Data de saída")
    observacoes = forms.CharField(
        max_length=500, required=False, label="Observações"
    )


class ResponsavelForm(forms.Form):
    responsavel_id = forms.IntegerField(
        required=False, widget=forms.HiddenInput
    )
    nome = forms.CharField(
        max_length=100,
        label="Nome",
        widget=forms.TextInput(attrs={"class": "input"}),
    )
    senha = forms.CharField(
        required=False,
        min_length=4,
        max_length=128,
        strip=False,
        label="Senha",
        widget=forms.PasswordInput(attrs={"class": "input"}),
    )
    coordenacao = forms.ChoiceField(
        choices=Coordenacao.choices,
        label="Coordenação",
        widget=forms.Select(attrs={"class": "input"}),
    )
