<div align="center">
  <img src="static/img/Logo_do_Museu_Goeldi.png" alt="Logotipo do projeto" width="90">
  <h1>Sistema de Gestão Laboratorial</h1>
  <p>Controle de estoque e movimentação de reagentes químicos entre almoxarifado e coordenações de pesquisa.</p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
    <img src="https://img.shields.io/badge/Django-5.2%2B-092E20?logo=django&logoColor=white" alt="Django 5.2+">
    <img src="https://img.shields.io/badge/MySQL%2FMariaDB-8.0%2B-4479A1?logo=mysql&logoColor=white" alt="MySQL ou MariaDB">
    <img src="https://img.shields.io/badge/testes-16%20passando-9FB058" alt="16 testes passando">
    <img src="https://img.shields.io/badge/status-conclu%C3%ADdo-4F7B82" alt="Status concluído">
  </p>
</div>

![Página Inicial do sistema](screenshots/01-pagina-inicial.png)

## Sobre o projeto

O **Sistema de Gestão Laboratorial** é uma aplicação web monolítica desenvolvida em **Django** a partir do meu período de estágio no Museu Paraense Emílio Goeldi. O sistema simula o fluxo de controle de substâncias químicas entre um almoxarifado central e coordenações de pesquisa, cobrindo cadastro de reagentes, entradas em lote, saídas com baixa automática de estoque, filtros e gestão de responsáveis técnicos.

O projeto foi construído a partir de uma necessidade real de organização de inventário laboratorial, mas utiliza **apenas dados fictícios e anonimizados**. Não há vínculo oficial com o Museu Paraense Emílio Goeldi nem exposição de informações internas.

### O que o projeto demonstra

- Modelagem de dados e regras de negócio com Django ORM.
- Operações em lote com validação no navegador e no servidor.
- Controle transacional de estoque, incluindo concorrência e baixa por validade.
- Interface responsiva com CSS puro, construída a partir de um guia de estilos.
- Autenticação de senhas com hash e separação de configurações por ambiente.
- Testes automatizados cobrindo os principais fluxos e regras do sistema.

## Funcionalidades

### Página Inicial
- Estoque consolidado com reagente, FISPQ, estante, coordenação, unidade, validade, quantidade e controlador.
- Busca por reagente, FISPQ, estante ou controlador.
- Filtro por coordenação: `ALMOXARIFADO`, `COCTE`, `COBOT` e `COZOO`.
- Ordenação por validade ou ordem alfabética.
- Datas formatadas no padrão brasileiro (`DD/MM/AAAA`).

### Registro de Entrada
- Formulário em duas linhas com todos os dados do reagente.
- Montagem de um lote temporário antes da gravação no banco.
- Inclusão, edição, exclusão e finalização do lote.
- Validação dos itens no front-end e revalidação no back-end.
- Gravação do lote em uma única transação.

### Controle de Saída
- Autocomplete de reagentes já cadastrados no estoque.
- Registro de requisitante, quantidade, coordenação, controlador, data e observações.
- Baixa automática do estoque ao confirmar o lote.
- Consumo prioritário dos lotes com validade mais próxima.
- Bloqueio de saídas com estoque insuficiente, sem alterações parciais.

### Cadastro de Responsável
- Tabela de responsáveis cadastrados por coordenação.
- Limite de dois responsáveis por coordenação.
- Substituição de um responsável existente por seleção na tabela.
- Senhas armazenadas com `make_password`, nunca em texto puro.

### Dados de demonstração
- Comando Django idempotente para popular o banco:
  ```bash
  python manage.py popular_dados
  ```
- Responsáveis fictícios com senha de demonstração `demo1234`.
- Cinco reagentes fictícios distribuídos entre as coordenações.

## Screenshots

| Página Inicial | Registro de Entrada |
| --- | --- |
| ![Página Inicial](screenshots/01-pagina-inicial.png) | ![Registro de Entrada](screenshots/02-registro-entrada.png) |

| Controle de Saída | Cadastro de Responsável |
| --- | --- |
| ![Controle de Saída](screenshots/03-controle-saida.png) | ![Cadastro de Responsável](screenshots/04-cadastro-responsavel.png) |

## Stack utilizada

| Camada | Tecnologia |
| --- | --- |
| Linguagem | Python 3.10+ |
| Backend | Django 5.2+ (arquitetura MVT) |
| Banco de dados | MySQL 8+ ou MariaDB 10.11+ |
| Conector | PyMySQL |
| Frontend | HTML5, CSS3 puro e JavaScript vanilla |
| Configuração | python-dotenv |
| Testes | Django TestCase |
| Versionamento | Git e GitHub |

## Arquitetura e decisões técnicas

- **Django MVT sem SPA:** toda a renderização é feita no servidor, mantendo o projeto simples e adequado ao escopo.
- **Lote temporário no navegador:** os itens são mantidos em uma tabela em JavaScript e enviados como JSON apenas na finalização.
- **Validação em duas camadas:** o navegador orienta o usuário, mas o servidor revalida todos os campos com formulários Django.
- **Transações atômicas:** entradas e saídas usam `transaction.atomic()` para evitar gravações parciais.
- **Controle de concorrência:** a baixa de estoque usa `select_for_update()` para bloquear os registros durante a operação.
- **Baixa por validade:** quando existem múltiplos lotes do mesmo reagente, o sistema consome primeiro os de validade mais próxima.
- **Segurança:** CSRF habilitado, ORM contra SQL injection, senhas com hash e credenciais fora do versionamento.
- **Seed idempotente:** o comando de dados fictícios pode ser executado várias vezes sem duplicar registros.

## Estrutura do projeto

```text
sistema-gestao-laboratorial/
├── core/                         # Configurações do projeto Django
│   ├── settings.py
│   └── urls.py
├── inventario/                   # App principal
│   ├── management/
│   │   └── commands/
│   │       └── popular_dados.py
│   ├── migrations/
│   ├── templates/inventario/     # Base, início, entrada, saída e responsáveis
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── docs/
│   └── ESPECIFICACAO.md          # Especificação técnica original
├── screenshots/                  # Capturas de tela usadas neste README
├── static/
│   ├── css/style.css
│   ├── js/lote.js
│   └── img/
├── .env.example
├── manage.py
├── requirements.txt
└── README.md
```

## Como executar localmente

### 1. Clonar o repositório

```bash
git clone https://github.com/belemdebelem/sistema-gestao-laboratorial.git
cd sistema-gestao-laboratorial
```

### 2. Criar o ambiente virtual

```bash
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Preparar o MySQL/MariaDB

Exemplo no Fedora:

```bash
sudo dnf install mariadb-server
sudo systemctl enable --now mariadb
sudo mariadb-secure-installation
```

Abra o shell do banco:

```bash
sudo mariadb
```

E execute:

```sql
CREATE DATABASE IF NOT EXISTS db_laboratorio_demo
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

DROP USER IF EXISTS 'lab_demo'@'localhost';
DROP USER IF EXISTS 'lab_demo'@'127.0.0.1';

CREATE USER 'lab_demo'@'localhost' IDENTIFIED BY 'senha_ficticia';
CREATE USER 'lab_demo'@'127.0.0.1' IDENTIFIED BY 'senha_ficticia';

GRANT ALL PRIVILEGES ON db_laboratorio_demo.* TO 'lab_demo'@'localhost';
GRANT ALL PRIVILEGES ON db_laboratorio_demo.* TO 'lab_demo'@'127.0.0.1';

FLUSH PRIVILEGES;
exit;
```

> Para executar sem MySQL/MariaDB, copie `.env.example` para `.env` e use `DB_ENGINE=django.db.backends.sqlite3` e `DB_NAME=db.sqlite3`.

### 4. Configurar as variáveis de ambiente

```bash
cp .env.example .env
```

Preencha `SECRET_KEY`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` e `DB_PORT`.

### 5. Aplicar migrações, popular dados e executar

```bash
python manage.py migrate
python manage.py popular_dados
python manage.py runserver
```

Acesse `http://127.0.0.1:8000/`.

## Testes

O projeto possui **16 testes automatizados** cobrindo filtros, busca, ordenação, entrada em lote, baixa de estoque, estoque insuficiente, consumo por validade, limite de responsáveis, substituição e hash de senha.

```bash
python manage.py check
python manage.py test
```

## Limitações e próximos passos

- Adicionar autenticação e autorização por coordenação.
- Implementar trilha de auditoria para entradas, saídas e alterações de cadastro.
- Criar vínculo explícito entre movimentações e lotes de estoque.
- Adicionar paginação e exportação de relatórios.
- Configurar CI, containerização e ambiente de deploy.
- Ampliar a cobertura de testes para cenários de concorrência.

## Documentação técnica

A especificação original do projeto, com modelagem, guia visual e detalhes funcionais, está disponível em:

- [Especificação técnica](docs/ESPECIFICACAO.md)

## Autor

**Belém Ribeiro**

- GitHub: [@belemdebelem](https://github.com/belemdebelem)
- Email: [belemcampeloribeiro@gmail.com](mailto:belemcampeloribeiro@gmail.com)

---

> **Aviso:** este é um projeto demonstrativo de portfólio. Todos os nomes, reagentes, credenciais e movimentações são fictícios. O projeto não possui vínculo oficial com o Museu Paraense Emílio Goeldi.
