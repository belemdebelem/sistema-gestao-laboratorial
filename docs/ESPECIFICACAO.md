# Sistema de Gestão Laboratorial — Especificação Técnica

> **Documento de especificação original.** Este arquivo preserva o guia técnico, visual e funcional usado na construção do projeto. Para a apresentação de portfólio, consulte o [README principal](../README.md).

> **Nota para a LLM / Desenvolvedor:** Este documento serve como especificação técnica, visual e funcional completa para a implementação de um sistema web de controle de substâncias químicas e reagentes laboratoriais. O projeto tem fins estritamente demonstrativos (portfólio), devendo ser simples, conciso, monolítico e conter **apenas dados fictícios e anonimizados**.

---

## 1. Visão Geral e Stack Tecnológica

O sistema gerencia o estoque de reagentes químicos entre o Almoxarifado e as coordenações de pesquisa (COCTE, COBOT, COZOO), permitindo o registro de entradas, baixas (saídas), filtragem de estoque e gerenciamento básico de responsáveis técnicos.

* **Linguagem:** Python 3.10+
* **Framework Backend:** Django 5.2+ (Arquitetura MVT padrão, sem necessidade de APIs REST complexas ou SPA)
* **Banco de Dados:** MySQL 8.0+ ou MariaDB 10.11+ (conector `PyMySQL`, evitando dependência de compilação do `mysqlclient`)
* **Frontend:** HTML5, CSS3 puro (ou Bootstrap 5 altamente customizado para seguir rigorosamente o guia de estilos abaixo) e Vanilla JavaScript (para manipulação das listas temporárias antes do envio e filtros).
* **Repositório Oficial:** `https://github.com/belemdebelem/sistema-gestao-laboratorial.git`

---

## 2. Identidade Visual e Guia de Estilos (UI/UX)

A interface deve replicar fielmente o layout limpo, institucional e funcional apresentado nos wireframes/prints de referência.

### 2.1. Paleta de Cores (Extraída das Telas)
* **Fundo Principal (Conteúdo):** `#F8F7F2` (Off-white / Creme bem claro)
* **Fundo da Barra Lateral (Sidebar):** `#EFECE6` (Bege acinzentado suave)
* **Fundo de Inputs e Tabelas:** `#FFFFFF` (Branco puro) com linhas alternadas em `#FAF9F5`
* **Botão Primário / Ação Positiva / Filtros de Coordenação:** `#9FB058` (Verde oliva/musgo claro) — *Hover:* `#8A9A49`
* **Botão Destrutivo (Excluir):** `#C04838` (Vermelho terracota) — *Hover:* `#A63B2D`
* **Botão Secundário (Editar):** `#4F7B82` (Azul petróleo acinzentado) — *Hover:* `#3F656B`
* **Bordas e Contornos:** `#8C8C8C` (Cinza médio para inputs e botões da sidebar) e `#D6D3CD` (Cinza claro para divisórias de tabela)
* **Texto Principal:** `#1F1F1F` (Quase preto)
* **Tags de Ordenação (Pílulas):** Borda `#4F7B82` (1.5px sólido), texto `#1F1F1F`, fundo transparente/branco.

### 2.2. Tipografia e Layout Geral
* **Fonte:** `'Segoe UI'`, `'Roboto'`, `Helvetica`, `Arial`, `sans-serif`.
* **Estrutura de Tela (Grid):**
  * **Sidebar Fixa à Esquerda (`width: 220px`, `height: 100vh`):**
    * Topo: Logotipo centralizado (`static/img/Logo_do_Museu_Goeldi.png`, largura máxima `90px`).
    * Meio: Botões de navegação (`Página Inicial`, `Registro de Entrada`, `Controle de Saída`).
    * Rodapé da Sidebar: Botão `Cadastro de Responsável` fixado na parte inferior.
    * Estilo dos botões da sidebar: Fundo transparente, borda `1px solid #8C8C8C`, `border-radius: 10px`, texto alinhado ao centro com pequeno ícone à esquerda, margem vertical de `8px`.
  * **Área de Conteúdo Principal (`flex: 1`, `padding: 20px 30px`):**
    * Canto superior esquerdo: Botão hambúrguer (`☰`) discreto (`border: 1px solid #8C8C8C`, `border-radius: 6px`) para recolher/expandir a sidebar em telas menores.
    * Título da página centralizado no topo (`font-size: 22px`, `font-weight: 500`).
    * Barra de pesquisa no canto superior direito: Input arredondado (`border-radius: 20px`) acompanhado de um botão circular com ícone de lupa (`🔍`).

### 2.3. Componentes Específicos
* **Inputs e Selects:** Altura de `34px`, fundo `#FFFFFF`, borda `1px solid #8C8C8C`, `border-radius: 10px`, `padding: 0 12px`. Labels posicionadas à esquerda do campo na mesma linha (`display: flex; align-items: center; gap: 8px`).
* **Botões de Ação:** `border-radius: 10px`, `padding: 8px 24px`, sem borda, texto em negrito (`font-weight: 600`), cor do texto `#1F1F1F` nos botões verdes e `#FFFFFF` nos botões vermelho e azul.
* **Tabelas:** Ocupam 100% da largura disponível, borda externa `1px solid #8C8C8C`, cabeçalho fixo com fundo `#FAF9F5`, colunas separadas por linhas verticais sutis (`#E0DDD7`), altura fixa com barra de rolagem interna (`overflow-y: auto; max-height: 450px`) e coluna inicial numerada sequencialmente (`1, 2, 3...`).

---

## 3. Modelagem de Dados (MySQL / Django Models)

Crie um app principal chamado `inventario` com os seguintes modelos simplificados:

### 3.1. `Responsavel` (Coordenação / Usuários)
Gerencia os responsáveis técnicos que operam o sistema.
* `id`: AutoField (PK)
* `nome`: CharField(max_length=100) — *Ex: "Pesquisador Alfa", "Técnico Beta"*
* `senha`: CharField(max_length=128) — *(Para fins de portfólio, pode usar `make_password` do Django ou autenticação simples)*
* `coordenacao`: CharField(max_length=20, choices=[`ALMOXARIFADO`, `COCTE`, `COBOT`, `COZOO`])

### 3.2. `Substancia` (Estoque Geral)
Representa o inventário consolidado exibido na Página Inicial.
* `id`: AutoField (PK)
* `reagente`: CharField(max_length=150) — *Nome da substância química*
* `fispq`: CharField(max_length=50) — *Código ou número da Ficha de Informações de Segurança*
* `armario_estante`: CharField(max_length=50) — *Localização física (ex: "Armário 01", "Estante B")*
* `coordenacao`: CharField(max_length=20) — *Coordenação detentora (`ALMOXARIFADO`, `COCTE`, `COBOT`, `COZOO`)*
* `unidade`: CharField(max_length=30) — *Unidade de medida ou código de lote/frasco (ex: "500 mL", "100 g", "Frasco 04")*
* `validade`: DateField()
* `quantidade`: IntegerField()
* `controlador`: CharField(max_length=50) — *Órgão fiscalizador ou tipo de controle (ex: "PF" - Polícia Federal, "Exército", "Isento")*

### 3.3. `MovimentacaoSaida` (Histórico de Baixas)
Registra as retiradas de substâncias do laboratório.
* `id`: AutoField (PK)
* `reagente`: CharField(max_length=150)
* `requisitante`: CharField(max_length=100)
* `unidade`: CharField(max_length=30)
* `quantidade`: IntegerField()
* `coordenacao`: CharField(max_length=20)
* `controlador`: CharField(max_length=50)
* `data_saida`: DateField()
* `observacoes`: TextField(blank=True, null=True)

---

## 4. Especificação Funcional das Telas

### 4.1. Página Inicial (`/`)
* **Título:** "Coordenação Geral" (ou o nome da coordenação filtrada).
* **Controles Superiores:**
  * Botão verde `Limpar` ao lado da barra de busca (reseta todos os filtros e pesquisas).
  * Pílulas de ordenação clicáveis: `[ VALIDADE ]` (ordena das datas mais próximas/vencidas para as mais distantes) e `[ ORDEM ALFABÉTICA ]` (ordena A-Z pelo nome do reagente).
  * 4 Botões de filtro por coordenação distribuídos horizontalmente: `ALMOXARIFADO`, `COCTE`, `COBOT`, `COZOO`. Ao clicar, filtra a tabela apenas para aquela coordenação.
* **Tabela de Exibição:**
  * Colunas: `#` | `Reagente` | `FISPQ` | `Estante` | `Coordenação` | `Unidade` | `Validade` (formato `DD/MM/AAAA`) | `Quantidade` | `Controlador`.

### 4.2. Registro de Entrada (`/entrada/`)
* **Formulário Superior (2 linhas):**
  * Linha 1: `Nome do reagente` (text), `FISPQ` (text), `Quantidade` (number), `Validade` (date).
  * Linha 2: `Coordenação` (select), `Controlador` (select: PF, Exército, Civil, Livre), `Armário` (text), `Unidade` (text).
  * Botões abaixo do formulário: `Limpar` (esquerda, verde) e `Adicionar` (direita, verde).
* **Fluxo de Lote (Tabela Temporária):**
  * Ao clicar em `Adicionar`, o item é inserido na tabela central (via JavaScript ou sessão) sem salvar no banco ainda.
  * Colunas: `Reagente` | `FISPQ` | `Armário` | `Coordenação` | `Unidade` | `Validade` | `Quantidade` | `Controlador`.
  * Rodapé da tabela: Botões `Excluir` (vermelho) e `Editar` (azul) à esquerda para manipular a linha selecionada; Botão `Finalizar` (verde) à direita, que envia o lote via `POST` para o Django, salvando todas as substâncias na tabela `Substancia` do MySQL.

### 4.3. Controle de Saída (`/saida/`)
* **Formulário Superior (2 linhas):**
  * Linha 1: `Nome do reagente` (text/datalist com autocomplete do estoque), `Requisitante` (text), `Unidade` (text), `Quantidade` (number).
  * Linha 2: `Coordenação` (select), `Controlador` (select), `Data de Saída` (date), `Observações` (text).
  * Botões: `Limpar` (esquerda) e `Adicionar` (direita).
* **Fluxo de Baixa:**
  * Funciona em lote igual à tela de entrada.
  * Colunas: `#` | `Reagente` | `Requisitante` | `Unidade` | `Quantidade` | `Coordenação` | `Controlador` | `Data Saída` | `Observações`.
  * Rodapé: `Excluir` (vermelho), `Editar` (azul) à esquerda; `Dar Baixa` (verde) à direita.
  * Ao clicar em `Dar Baixa`, o backend registra na tabela `MovimentacaoSaida` e subtrai a quantidade correspondente do estoque na tabela `Substancia`.

### 4.4. Cadastro de Responsável (`/responsaveis/`)
* **Tabela Superior Centralizada (`width: 50%`):**
  * Colunas: `Coordenação` | `Nome`. Exibe os responsáveis atualmente cadastrados. Ao clicar em uma linha, seleciona o usuário.
* **Formulário Inferior Centralizado:**
  * Subtítulo: *"Cadastrar:"*
  * Nota explicativa: *"Observação: Pode cadastrar apenas dois responsáveis técnicos. Selecione o usuário que deseja substituir"*
  * Campos empilhados verticalmente: `Nome:`, `Senha:`, `Coordenação:` (select).
  * Botão largo verde abaixo dos campos: `Atualizar`.
  * **Regra de Negócio:** O sistema deve limitar o cadastro a no máximo 2 responsáveis ativos (ou 2 por coordenação, mantendo a regra simples). Se já existirem 2, o usuário deve clicar em um na tabela superior para substituí-lo ao clicar em `Atualizar`.

---

## 5. Política de Anonimização e Dados Fictícios (Seed)

**ATENÇÃO:** Este projeto será hospedado em um repositório público no GitHub. **Nenhuma informação real** de servidores, pesquisadores, senhas reais ou inventário interno real do Museu Paraense Emílio Goeldi deve ser utilizada.

Crie um comando de gerenciamento Django (`python manage.py popular_dados`) que popule o banco MySQL com dados puramente fictícios para demonstração:

1. **Responsáveis Fictícios:**
   * Nome: `Responsável Demonstração 01` | Coordenação: `COCTE`
   * Nome: `Responsável Demonstração 02` | Coordenação: `ALMOXARIFADO`
2. **Substâncias Fictícias (Exemplos para o Seed):**
   * `Acetato de Butila` | FISPQ: `FISPQ-001` | Estante: `ARM-01` | Coord: `COCTE` | Unidade: `500 mL` | Validade: `2027-05-15` | Qtd: `4` | Controlador: `PF`
   * `Ácido Acético Glacial` | FISPQ: `FISPQ-002` | Estante: `ARM-01` | Coord: `COCTE` | Unidade: `1000 mL` | Validade: `2026-11-20` | Qtd: `11` | Controlador: `PF`
   * `Álcool Etílico Absoluto` | FISPQ: `FISPQ-003` | Estante: `EST-02` | Coord: `COBOT` | Unidade: `1000 mL` | Validade: `2028-01-10` | Qtd: `25` | Controlador: `Isento`
   * `Formol 10% Tamponado` | FISPQ: `FISPQ-004` | Estante: `EST-04` | Coord: `COZOO` | Unidade: `5000 mL` | Validade: `2026-08-30` | Qtd: `8` | Controlador: `Exército`
   * `Cloreto de Sódio P.A.` | FISPQ: `FISPQ-005` | Estante: `ALM-A1` | Coord: `ALMOXARIFADO` | Unidade: `500 g` | Validade: `2029-03-12` | Qtd: `15` | Controlador: `Isento`

---

## 6. Estrutura de Diretórios Esperada

```text
sistema-gestao-laboratorial/
├── manage.py
├── requirements.txt          # Django, PyMySQL, python-dotenv, cryptography
├── .env.example              # Template de credenciais do MySQL (nunca commitar o .env real)
├── README.md                 # Este arquivo
├── core/                     # Configurações do projeto Django
│   ├── settings.py
│   └── urls.py
├── inventario/               # App principal
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── management/
│   │   └── commands/
│   │       └── popular_dados.py
│   └── templates/
│       └── inventario/
│           ├── base.html          # Contém a Sidebar fixa e o layout base
│           ├── index.html         # Página Inicial
│           ├── entrada.html       # Registro de Entrada
│           ├── saida.html         # Controle de Saída
│           └── responsaveis.html  # Cadastro de Responsável
└── static/
    ├── css/
    │   └── style.css              # Folha de estilo fiel à Seção 2
    ├── js/
    │   └── lote.js                # Lógica de adicionar/editar/excluir linhas antes de enviar
    └── img/
        └── Logo_do_Museu_Goeldi.png
```

---

## 7. Instruções de Instalação e Execução (Para o Usuário Final)

1. **Clonar o repositório:**
   ```bash
   git clone https://github.com/belemdebelem/sistema-gestao-laboratorial.git
   cd sistema-gestao-laboratorial
   ```
2. **Criar ambiente virtual e instalar dependências:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # No Windows: venv\Scripts\activate
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
3. **Instalar e preparar o MySQL/MariaDB (exemplo Fedora):**
   ```bash
   sudo dnf install mariadb-server
   sudo systemctl enable --now mariadb
   sudo mariadb-secure-installation
   ```
   Abra o shell do banco com `sudo mariadb` e crie o banco e o usuário da demonstração:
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
   ```
4. **Configurar variáveis de ambiente:**
   * Copie `.env.example` para `.env`.
   * Preencha `SECRET_KEY`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` e `DB_PORT`.
   * Para executar sem MySQL/MariaDB, defina `DB_ENGINE=django.db.backends.sqlite3` e `DB_NAME=db.sqlite3`.
5. **Aplicar migrações e popular dados fictícios:**
   ```bash
   python manage.py migrate
   python manage.py popular_dados
   ```
   Os responsáveis de demonstração usam a senha fictícia `demo1234`.
6. **Executar testes e iniciar o servidor:**
   ```bash
   python manage.py check
   python manage.py test
   python manage.py runserver
   ```
   Acesse `http://127.0.0.1:8000/` no navegador.