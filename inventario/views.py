import json

from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import EntradaItemForm, ResponsavelForm, SaidaItemForm
from .models import (
    Controlador,
    Coordenacao,
    MovimentacaoSaida,
    Responsavel,
    Substancia,
)

LIMITE_RESPONSAVEIS_POR_COORDENACAO = 2


class LoteEstoqueError(Exception):
    def __init__(self, erros):
        super().__init__("; ".join(erros))
        self.erros = erros


def _link_com(request, **overrides):
    params = request.GET.copy()
    for chave, valor in overrides.items():
        if valor is None or valor == "":
            params.pop(chave, None)
        else:
            params[chave] = valor
    query = params.urlencode()
    return f"{request.path}?{query}" if query else request.path


def _ler_itens(raw):
    if not raw:
        return []
    try:
        dados = json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return None
    if not isinstance(dados, list):
        return None
    return [item for item in dados if isinstance(item, dict)]


def _descrever_erros(numero, form):
    detalhes = []
    for campo, erros in form.errors.items():
        rotulo = form.fields[campo].label if campo in form.fields else campo
        detalhes.append(f"{rotulo}: {' '.join(erros)}")
    return f"Linha {numero}: " + "; ".join(detalhes)


def index(request):
    busca = request.GET.get("q", "").strip()
    coordenacao = request.GET.get("coord", "").strip().upper()
    ordenacao = request.GET.get("sort", "validade").strip()

    substancias = Substancia.objects.all()

    if busca:
        substancias = substancias.filter(
            Q(reagente__icontains=busca)
            | Q(fispq__icontains=busca)
            | Q(armario_estante__icontains=busca)
            | Q(controlador__icontains=busca)
        )

    if coordenacao in Coordenacao.values:
        substancias = substancias.filter(coordenacao=coordenacao)
    else:
        coordenacao = ""

    if ordenacao not in {"validade", "alfabetica"}:
        ordenacao = "validade"

    if ordenacao == "alfabetica":
        substancias = substancias.order_by("reagente", "id")
    else:
        substancias = substancias.order_by("validade", "reagente", "id")

    titulo = (
        Coordenacao(coordenacao).label if coordenacao else "Coordenação Geral"
    )

    links = {
        "limpar": request.path,
        "validade": _link_com(request, sort="validade"),
        "alfabetica": _link_com(request, sort="alfabetica"),
    }
    coordenacao_links = [
        {
            "valor": valor,
            "rotulo": rotulo,
            "url": _link_com(request, coord=valor),
            "ativo": coordenacao == valor,
        }
        for valor, rotulo in Coordenacao.choices
    ]

    context = {
        "substancias": substancias,
        "busca": busca,
        "coordenacao_selecionada": coordenacao,
        "ordenacao": ordenacao,
        "titulo": titulo,
        "links": links,
        "coordenacao_links": coordenacao_links,
        "coordenacoes": Coordenacao.choices,
    }
    return render(request, "inventario/index.html", context)


@require_http_methods(["GET", "POST"])
def entrada(request):
    itens = []

    if request.method == "POST":
        itens = _ler_itens(request.POST.get("itens", ""))

        if itens is None:
            messages.error(request, "O lote enviado é inválido. Tente novamente.")
            itens = []
        elif not itens:
            messages.error(request, "Adicione ao menos um item antes de finalizar.")
        else:
            erros = []
            validos = []
            for numero, item in enumerate(itens, start=1):
                form = EntradaItemForm(item)
                if form.is_valid():
                    validos.append(form.cleaned_data)
                else:
                    erros.append(_descrever_erros(numero, form))

            if erros:
                for erro in erros:
                    messages.error(request, erro)
            else:
                with transaction.atomic():
                    Substancia.objects.bulk_create(
                        [Substancia(**dados) for dados in validos]
                    )
                messages.success(
                    request,
                    f"{len(validos)} item(ns) registrado(s) no estoque com sucesso.",
                )
                return redirect("inventario:entrada")

    context = {
        "itens": itens,
        "coordenacoes": Coordenacao.choices,
        "controladores": Controlador.choices,
    }
    return render(request, "inventario/entrada.html", context)


@require_http_methods(["GET", "POST"])
def saida(request):
    itens = []

    if request.method == "POST":
        itens = _ler_itens(request.POST.get("itens", ""))

        if itens is None:
            messages.error(request, "O lote enviado é inválido. Tente novamente.")
            itens = []
        elif not itens:
            messages.error(request, "Adicione ao menos um item antes de dar baixa.")
        else:
            erros = []
            validos = []
            for numero, item in enumerate(itens, start=1):
                form = SaidaItemForm(item)
                if form.is_valid():
                    validos.append(form.cleaned_data)
                else:
                    erros.append(_descrever_erros(numero, form))

            if erros:
                for erro in erros:
                    messages.error(request, erro)
            else:
                try:
                    with transaction.atomic():
                        for numero, dados in enumerate(validos, start=1):
                            lotes = list(
                                Substancia.objects.select_for_update()
                                .filter(
                                    reagente__iexact=dados["reagente"],
                                    coordenacao=dados["coordenacao"],
                                )
                                .order_by("validade", "id")
                            )

                            if not lotes:
                                raise LoteEstoqueError(
                                    [
                                        f"Linha {numero}: reagente "
                                        f"'{dados['reagente']}' não encontrado no "
                                        f"estoque da coordenação "
                                        f"{dados['coordenacao']}."
                                    ]
                                )

                            disponivel = sum(lote.quantidade for lote in lotes)
                            if disponivel < dados["quantidade"]:
                                raise LoteEstoqueError(
                                    [
                                        f"Linha {numero}: estoque insuficiente para "
                                        f"'{dados['reagente']}'. Disponível: "
                                        f"{disponivel}; solicitado: "
                                        f"{dados['quantidade']}."
                                    ]
                                )

                            restante = dados["quantidade"]
                            for lote in lotes:
                                if restante <= 0:
                                    break
                                baixa = min(lote.quantidade, restante)
                                lote.quantidade -= baixa
                                lote.save(update_fields=["quantidade"])
                                restante -= baixa

                            MovimentacaoSaida.objects.create(**dados)

                    messages.success(
                        request,
                        f"{len(validos)} item(ns) baixado(s) do estoque com sucesso.",
                    )
                    return redirect("inventario:saida")
                except LoteEstoqueError as exc:
                    for erro in exc.erros:
                        messages.error(request, erro)

    reagentes = list(
        Substancia.objects.order_by("reagente")
        .values_list("reagente", flat=True)
        .distinct()
    )

    context = {
        "itens": itens,
        "reagentes": reagentes,
        "coordenacoes": Coordenacao.choices,
        "controladores": Controlador.choices,
    }
    return render(request, "inventario/saida.html", context)


def _contagens_responsaveis():
    return [
        {
            "valor": valor,
            "rotulo": rotulo,
            "quantidade": Responsavel.objects.filter(coordenacao=valor).count(),
        }
        for valor, rotulo in Coordenacao.choices
    ]


@require_http_methods(["GET", "POST"])
def responsaveis(request):
    form = ResponsavelForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        dados = form.cleaned_data
        selecionado_id = dados.get("responsavel_id")

        try:
            with transaction.atomic():
                if selecionado_id:
                    try:
                        responsavel = Responsavel.objects.select_for_update().get(
                            pk=selecionado_id
                        )
                    except Responsavel.DoesNotExist as exc:
                        raise ValueError(
                            "O responsável selecionado não foi encontrado."
                        ) from exc

                    outros = (
                        Responsavel.objects.select_for_update()
                        .filter(coordenacao=dados["coordenacao"])
                        .exclude(pk=responsavel.pk)
                        .count()
                    )
                    if outros >= LIMITE_RESPONSAVEIS_POR_COORDENACAO:
                        raise ValueError(
                            "Esta coordenação já possui dois responsáveis. "
                            "Selecione um deles para substituir."
                        )

                    responsavel.nome = dados["nome"]
                    responsavel.coordenacao = dados["coordenacao"]
                    if dados["senha"]:
                        responsavel.definir_senha(dados["senha"])
                    responsavel.save()
                    messages.success(
                        request, "Responsável atualizado com sucesso."
                    )
                else:
                    if not dados["senha"]:
                        raise ValueError(
                            "Informe uma senha para cadastrar um novo responsável."
                        )

                    total = (
                        Responsavel.objects.select_for_update()
                        .filter(coordenacao=dados["coordenacao"])
                        .count()
                    )
                    if total >= LIMITE_RESPONSAVEIS_POR_COORDENACAO:
                        raise ValueError(
                            "Esta coordenação já possui dois responsáveis. "
                            "Selecione um deles na tabela para substituir."
                        )

                    responsavel = Responsavel(
                        nome=dados["nome"], coordenacao=dados["coordenacao"]
                    )
                    responsavel.definir_senha(dados["senha"])
                    responsavel.save()
                    messages.success(
                        request, "Responsável cadastrado com sucesso."
                    )

            return redirect("inventario:responsaveis")
        except ValueError as exc:
            messages.error(request, str(exc))

    if request.method == "POST" and not form.is_valid():
        for campo, erros in form.errors.items():
            rotulo = form.fields[campo].label if campo in form.fields else campo
            messages.error(request, f"{rotulo}: {' '.join(erros)}")

    context = {
        "form": form,
        "responsaveis": Responsavel.objects.all(),
        "contagens": _contagens_responsaveis(),
        "limite": LIMITE_RESPONSAVEIS_POR_COORDENACAO,
    }
    return render(request, "inventario/responsaveis.html", context)
