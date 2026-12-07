from datetime import date

from django.core.management.base import BaseCommand

from inventario.models import (
    Controlador,
    Coordenacao,
    Responsavel,
    Substancia,
)


class Command(BaseCommand):
    help = "Popula o banco com dados fictícios para demonstração do sistema."

    def handle(self, *args, **options):
        responsaveis = [
            {
                "nome": "Responsável Demonstração 01",
                "coordenacao": Coordenacao.COCTE,
                "senha": "demo1234",
            },
            {
                "nome": "Responsável Demonstração 02",
                "coordenacao": Coordenacao.ALMOXARIFADO,
                "senha": "demo1234",
            },
        ]

        for dados in responsaveis:
            responsavel, criado = Responsavel.objects.get_or_create(
                nome=dados["nome"],
                defaults={"coordenacao": dados["coordenacao"]},
            )
            responsavel.coordenacao = dados["coordenacao"]
            if criado or not responsavel.senha:
                responsavel.definir_senha(dados["senha"])
            responsavel.save()

        substancias = [
            {
                "reagente": "Acetato de Butila",
                "fispq": "FISPQ-001",
                "armario_estante": "ARM-01",
                "coordenacao": Coordenacao.COCTE,
                "unidade": "500 mL",
                "validade": date(2027, 5, 15),
                "quantidade": 4,
                "controlador": Controlador.PF,
            },
            {
                "reagente": "Ácido Acético Glacial",
                "fispq": "FISPQ-002",
                "armario_estante": "ARM-01",
                "coordenacao": Coordenacao.COCTE,
                "unidade": "1000 mL",
                "validade": date(2026, 11, 20),
                "quantidade": 11,
                "controlador": Controlador.PF,
            },
            {
                "reagente": "Álcool Etílico Absoluto",
                "fispq": "FISPQ-003",
                "armario_estante": "EST-02",
                "coordenacao": Coordenacao.COBOT,
                "unidade": "1000 mL",
                "validade": date(2028, 1, 10),
                "quantidade": 25,
                "controlador": Controlador.ISENTO,
            },
            {
                "reagente": "Formol 10% Tamponado",
                "fispq": "FISPQ-004",
                "armario_estante": "EST-04",
                "coordenacao": Coordenacao.COZOO,
                "unidade": "5000 mL",
                "validade": date(2026, 8, 30),
                "quantidade": 8,
                "controlador": Controlador.EXERCITO,
            },
            {
                "reagente": "Cloreto de Sódio P.A.",
                "fispq": "FISPQ-005",
                "armario_estante": "ALM-A1",
                "coordenacao": Coordenacao.ALMOXARIFADO,
                "unidade": "500 g",
                "validade": date(2029, 3, 12),
                "quantidade": 15,
                "controlador": Controlador.ISENTO,
            },
        ]

        criados = 0
        atualizados = 0
        for dados in substancias:
            _, criado = Substancia.objects.update_or_create(
                fispq=dados["fispq"], defaults=dados
            )
            if criado:
                criados += 1
            else:
                atualizados += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Dados fictícios carregados: {len(responsaveis)} responsáveis, "
                f"{criados} substância(s) criada(s) e "
                f"{atualizados} atualizada(s)."
            )
        )
