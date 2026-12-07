import json
from datetime import date

from django.contrib.auth.hashers import check_password, make_password
from django.test import TestCase
from django.urls import reverse

from .models import (
    Controlador,
    Coordenacao,
    MovimentacaoSaida,
    Responsavel,
    Substancia,
)


def criar_substancia(**overrides):
    dados = {
        "reagente": "Reagente Teste",
        "fispq": "FISPQ-T01",
        "armario_estante": "ARM-T1",
        "coordenacao": Coordenacao.COCTE,
        "unidade": "500 mL",
        "validade": date(2027, 1, 10),
        "quantidade": 10,
        "controlador": Controlador.PF,
    }
    dados.update(overrides)
    return Substancia.objects.create(**dados)


def entrada_item(**overrides):
    dados = {
        "reagente": "Acetato de Etila",
        "fispq": "FISPQ-100",
        "quantidade": "3",
        "validade": "2027-06-15",
        "coordenacao": Coordenacao.COCTE,
        "controlador": Controlador.PF,
        "armario_estante": "ARM-02",
        "unidade": "500 mL",
    }
    dados.update(overrides)
    return dados


def saida_item(**overrides):
    dados = {
        "reagente": "Reagente Teste",
        "requisitante": "Pesquisador Demonstração",
        "unidade": "500 mL",
        "quantidade": "4",
        "coordenacao": Coordenacao.COCTE,
        "controlador": Controlador.PF,
        "data_saida": "2026-05-10",
        "observacoes": "Retirada para análise",
    }
    dados.update(overrides)
    return dados


class PaginaInicialTests(TestCase):
    def setUp(self):
        self.reagente_b = criar_substancia(
            reagente="Zinco em Pó",
            fispq="FISPQ-Z",
            validade=date(2028, 1, 1),
            coordenacao=Coordenacao.COBOT,
        )
        self.reagente_a = criar_substancia(
            reagente="Acetona P.A.",
            fispq="FISPQ-A",
            validade=date(2026, 4, 1),
            coordenacao=Coordenacao.COCTE,
        )

    def test_lista_e_ordena_por_validade(self):
        resposta = self.client.get(reverse("inventario:index"))

        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Acetona P.A.")
        self.assertContains(resposta, "Zinco em Pó")
        self.assertContains(resposta, "01/04/2026")
        conteudo = resposta.content.decode()
        self.assertLess(
            conteudo.index("Acetona P.A."), conteudo.index("Zinco em Pó")
        )

    def test_filtra_por_coordenacao(self):
        resposta = self.client.get(
            reverse("inventario:index"), {"coord": Coordenacao.COBOT}
        )

        self.assertContains(resposta, "Zinco em Pó")
        self.assertNotContains(resposta, "Acetona P.A.")
        self.assertContains(resposta, "COBOT")

    def test_busca_por_reagente(self):
        resposta = self.client.get(reverse("inventario:index"), {"q": "acetona"})

        self.assertContains(resposta, "Acetona P.A.")
        self.assertNotContains(resposta, "Zinco em Pó")

    def test_ordem_alfabetica(self):
        resposta = self.client.get(
            reverse("inventario:index"), {"sort": "alfabetica"}
        )

        conteudo = resposta.content.decode()
        self.assertLess(
            conteudo.index("Acetona P.A."), conteudo.index("Zinco em Pó")
        )


class EntradaTests(TestCase):
    def test_registra_lote_no_estoque(self):
        itens = [entrada_item(), entrada_item(reagente="Éter Etílico", fispq="FISPQ-101")]

        resposta = self.client.post(
            reverse("inventario:entrada"), {"itens": json.dumps(itens)}
        )

        self.assertRedirects(resposta, reverse("inventario:entrada"))
        self.assertEqual(Substancia.objects.count(), 2)
        self.assertTrue(
            Substancia.objects.filter(reagente="Acetato de Etila").exists()
        )

    def test_rejeita_item_invalido(self):
        item = entrada_item(quantidade="0")

        resposta = self.client.post(
            reverse("inventario:entrada"), {"itens": json.dumps([item])}
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(Substancia.objects.count(), 0)
        self.assertContains(resposta, "Quantidade")

    def test_rejeita_lote_vazio(self):
        resposta = self.client.post(
            reverse("inventario:entrada"), {"itens": "[]"}
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(Substancia.objects.count(), 0)
        self.assertContains(resposta, "ao menos um item")


class SaidaTests(TestCase):
    def test_dar_baixa_subtrai_estoque(self):
        substancia = criar_substancia(quantidade=10)

        resposta = self.client.post(
            reverse("inventario:saida"),
            {"itens": json.dumps([saida_item(quantidade="4")])},
        )

        self.assertRedirects(resposta, reverse("inventario:saida"))
        substancia.refresh_from_db()
        self.assertEqual(substancia.quantidade, 6)
        self.assertEqual(MovimentacaoSaida.objects.count(), 1)

    def test_baixa_insuficiente_nao_altera_estoque(self):
        substancia = criar_substancia(quantidade=3)

        resposta = self.client.post(
            reverse("inventario:saida"),
            {"itens": json.dumps([saida_item(quantidade="10")])},
        )

        self.assertEqual(resposta.status_code, 200)
        substancia.refresh_from_db()
        self.assertEqual(substancia.quantidade, 3)
        self.assertEqual(MovimentacaoSaida.objects.count(), 0)
        self.assertContains(resposta, "estoque insuficiente")

    def test_baixa_consome_lote_mais_proximo_da_validade(self):
        primeiro = criar_substancia(
            quantidade=3, validade=date(2026, 6, 1), fispq="FISPQ-1"
        )
        segundo = criar_substancia(
            quantidade=5, validade=date(2028, 6, 1), fispq="FISPQ-2"
        )

        self.client.post(
            reverse("inventario:saida"),
            {"itens": json.dumps([saida_item(quantidade="4")])},
        )

        primeiro.refresh_from_db()
        segundo.refresh_from_db()
        self.assertEqual(primeiro.quantidade, 0)
        self.assertEqual(segundo.quantidade, 4)

    def test_reagente_inexistente_nao_registra_baixa(self):
        resposta = self.client.post(
            reverse("inventario:saida"),
            {"itens": json.dumps([saida_item()])},
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(MovimentacaoSaida.objects.count(), 0)
        self.assertContains(resposta, "não encontrado")


class ResponsavelTests(TestCase):
    def criar_responsavel(self, nome, coordenacao=Coordenacao.COCTE):
        return Responsavel.objects.create(
            nome=nome,
            coordenacao=coordenacao,
            senha=make_password("senha123"),
        )

    def test_limita_dois_responsaveis_por_coordenacao(self):
        self.criar_responsavel("Um")
        self.criar_responsavel("Dois")

        resposta = self.client.post(
            reverse("inventario:responsaveis"),
            {
                "nome": "Três",
                "senha": "senha123",
                "coordenacao": Coordenacao.COCTE,
            },
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(
            Responsavel.objects.filter(coordenacao=Coordenacao.COCTE).count(), 2
        )
        self.assertContains(resposta, "dois responsáveis")

    def test_substitui_responsavel_selecionado(self):
        primeiro = self.criar_responsavel("Um")
        self.criar_responsavel("Dois")

        resposta = self.client.post(
            reverse("inventario:responsaveis"),
            {
                "responsavel_id": str(primeiro.pk),
                "nome": "Um Atualizado",
                "senha": "nova_senha",
                "coordenacao": Coordenacao.COCTE,
            },
        )

        self.assertRedirects(resposta, reverse("inventario:responsaveis"))
        self.assertEqual(
            Responsavel.objects.filter(coordenacao=Coordenacao.COCTE).count(), 2
        )
        primeiro.refresh_from_db()
        self.assertEqual(primeiro.nome, "Um Atualizado")
        self.assertTrue(check_password("nova_senha", primeiro.senha))

    def test_permite_dois_por_outra_coordenacao(self):
        self.criar_responsavel("Um", Coordenacao.COCTE)
        self.criar_responsavel("Dois", Coordenacao.COCTE)

        resposta = self.client.post(
            reverse("inventario:responsaveis"),
            {
                "nome": "Outro",
                "senha": "senha123",
                "coordenacao": Coordenacao.COBOT,
            },
        )

        self.assertRedirects(resposta, reverse("inventario:responsaveis"))
        self.assertEqual(
            Responsavel.objects.filter(coordenacao=Coordenacao.COBOT).count(), 1
        )

    def test_senha_e_armazenada_com_hash(self):
        self.client.post(
            reverse("inventario:responsaveis"),
            {
                "nome": "Novo",
                "senha": "senha123",
                "coordenacao": Coordenacao.COZOO,
            },
        )

        responsavel = Responsavel.objects.get(nome="Novo")
        self.assertNotEqual(responsavel.senha, "senha123")
        self.assertTrue(check_password("senha123", responsavel.senha))


class PaginasTests(TestCase):
    def test_telas_respondem(self):
        for nome in ("index", "entrada", "saida", "responsaveis"):
            resposta = self.client.get(reverse(f"inventario:{nome}"))
            self.assertEqual(resposta.status_code, 200)
