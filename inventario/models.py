from django.contrib.auth.hashers import check_password, make_password
from django.db import models


class Coordenacao(models.TextChoices):
    ALMOXARIFADO = "ALMOXARIFADO", "Almoxarifado"
    COCTE = "COCTE", "COCTE"
    COBOT = "COBOT", "COBOT"
    COZOO = "COZOO", "COZOO"


class Controlador(models.TextChoices):
    PF = "PF", "PF"
    EXERCITO = "Exército", "Exército"
    CIVIL = "Civil", "Civil"
    LIVRE = "Livre", "Livre"
    ISENTO = "Isento", "Isento"


class Responsavel(models.Model):
    nome = models.CharField(max_length=100)
    senha = models.CharField(max_length=128)
    coordenacao = models.CharField(max_length=20, choices=Coordenacao.choices)

    class Meta:
        ordering = ["coordenacao", "nome"]
        verbose_name = "responsável"
        verbose_name_plural = "responsáveis"

    def definir_senha(self, senha):
        self.senha = make_password(senha)

    def conferir_senha(self, senha):
        return check_password(senha, self.senha)

    def __str__(self):
        return f"{self.nome} ({self.get_coordenacao_display()})"


class Substancia(models.Model):
    reagente = models.CharField(max_length=150)
    fispq = models.CharField(max_length=50)
    armario_estante = models.CharField(max_length=50)
    coordenacao = models.CharField(max_length=20, choices=Coordenacao.choices)
    unidade = models.CharField(max_length=30)
    validade = models.DateField()
    quantidade = models.PositiveIntegerField()
    controlador = models.CharField(max_length=50, choices=Controlador.choices)

    class Meta:
        ordering = ["reagente", "id"]
        verbose_name = "substância"
        verbose_name_plural = "substâncias"

    def __str__(self):
        return self.reagente


class MovimentacaoSaida(models.Model):
    reagente = models.CharField(max_length=150)
    requisitante = models.CharField(max_length=100)
    unidade = models.CharField(max_length=30)
    quantidade = models.PositiveIntegerField()
    coordenacao = models.CharField(max_length=20, choices=Coordenacao.choices)
    controlador = models.CharField(max_length=50, choices=Controlador.choices)
    data_saida = models.DateField()
    observacoes = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["-data_saida", "-id"]
        verbose_name = "movimentação de saída"
        verbose_name_plural = "movimentações de saída"

    def __str__(self):
        return f"{self.reagente} - {self.data_saida:%d/%m/%Y}"
