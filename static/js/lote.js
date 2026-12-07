(function () {
    "use strict";

    function formatarData(valor) {
        if (!valor) {
            return "";
        }
        const partes = String(valor).split("-");
        if (partes.length === 3) {
            return partes[2] + "/" + partes[1] + "/" + partes[0];
        }
        return String(valor);
    }

    class LoteManager {
        constructor(options) {
            this.options = options;
            this.form = document.getElementById(options.formId);
            this.hidden = document.getElementById(options.hiddenId);
            this.body = document.getElementById(options.bodyId);
            this.empty = document.getElementById(options.emptyId);
            this.addButton = document.getElementById(options.addButtonId);
            this.clearButton = document.getElementById(options.clearButtonId);
            this.deleteButton = document.getElementById(options.deleteButtonId);
            this.editButton = document.getElementById(options.editButtonId);
            this.finalizeButton = document.getElementById(options.finalizeButtonId);
            this.items = [];
            this.selectedIndex = null;
            this.requiredFields =
                options.requireFields || Object.keys(options.fields);

            this.carregarDadosIniciais();
            this.vincularEventos();
            this.renderizar();
        }

        elemento(campo) {
            return document.getElementById(this.options.fields[campo]);
        }

        valorDoCampo(campo) {
            const elemento = this.elemento(campo);
            return elemento ? elemento.value.trim() : "";
        }

        definirValorDoCampo(campo, valor) {
            const elemento = this.elemento(campo);
            if (elemento) {
                elemento.value = valor == null ? "" : valor;
            }
        }

        carregarDadosIniciais() {
            const elemento = document.getElementById(this.options.initialDataId);
            if (!elemento) {
                return;
            }
            try {
                const dados = JSON.parse(elemento.textContent);
                if (Array.isArray(dados)) {
                    this.items = dados.map((item) => ({ ...item }));
                }
            } catch (erro) {
                this.items = [];
            }
        }

        vincularEventos() {
            this.addButton.addEventListener("click", () => this.adicionar());
            this.clearButton.addEventListener("click", () => this.limparFormulario());
            this.deleteButton.addEventListener("click", () => this.excluirSelecionado());
            this.editButton.addEventListener("click", () => this.editarSelecionado());

            this.finalizeButton.addEventListener("click", (evento) => {
                evento.preventDefault();
                this.finalizar();
            });

            this.body.addEventListener("click", (evento) => {
                const linha = evento.target.closest("tr");
                if (linha && linha.dataset.index != null) {
                    this.selecionarLinha(Number(linha.dataset.index));
                }
            });

            this.body.addEventListener("keydown", (evento) => {
                const linha = evento.target.closest("tr");
                if (!linha || linha.dataset.index == null) {
                    return;
                }
                if (evento.key === "Enter" || evento.key === " ") {
                    evento.preventDefault();
                    this.selecionarLinha(Number(linha.dataset.index));
                }
            });

            this.form.addEventListener("keydown", (evento) => {
                if (evento.key === "Enter" && evento.target.tagName !== "BUTTON") {
                    evento.preventDefault();
                    this.adicionar();
                }
            });
        }

        adicionar() {
            const item = {};
            for (const campo of Object.keys(this.options.fields)) {
                const valor = this.valorDoCampo(campo);
                if (this.requiredFields.includes(campo) && !valor) {
                    const rotulo =
                        (this.options.labels && this.options.labels[campo]) || campo;
                    window.alert("Preencha o campo: " + rotulo + ".");
                    const elemento = this.elemento(campo);
                    if (elemento) {
                        elemento.focus();
                    }
                    return;
                }
                item[campo] = valor;
            }

            if (Number(item.quantidade) <= 0 || Number.isNaN(Number(item.quantidade))) {
                window.alert("A quantidade deve ser um número maior que zero.");
                this.elemento("quantidade").focus();
                return;
            }

            this.items.push(item);
            this.selectedIndex = null;
            this.limparFormulario();
            this.renderizar();
        }

        limparFormulario() {
            for (const campo of Object.keys(this.options.fields)) {
                this.definirValorDoCampo(campo, "");
            }
            const primeiro = this.elemento(Object.keys(this.options.fields)[0]);
            if (primeiro) {
                primeiro.focus();
            }
        }

        selecionarLinha(indice) {
            this.selectedIndex = indice;
            this.renderizar();
        }

        editarSelecionado() {
            if (this.selectedIndex == null) {
                window.alert("Selecione uma linha para editar.");
                return;
            }
            const item = this.items[this.selectedIndex];
            for (const campo of Object.keys(this.options.fields)) {
                this.definirValorDoCampo(campo, item[campo] || "");
            }
            this.items.splice(this.selectedIndex, 1);
            this.selectedIndex = null;
            this.renderizar();
            const primeiro = this.elemento(Object.keys(this.options.fields)[0]);
            if (primeiro) {
                primeiro.focus();
            }
        }

        excluirSelecionado() {
            if (this.selectedIndex == null) {
                window.alert("Selecione uma linha para excluir.");
                return;
            }
            this.items.splice(this.selectedIndex, 1);
            this.selectedIndex = null;
            this.renderizar();
        }

        finalizar() {
            if (!this.items.length) {
                window.alert("Adicione ao menos um item antes de finalizar.");
                return;
            }
            this.atualizarHidden();
            this.form.submit();
        }

        atualizarHidden() {
            if (this.hidden) {
                this.hidden.value = JSON.stringify(this.items);
            }
        }

        renderizar() {
            this.body.textContent = "";

            this.items.forEach((item, indice) => {
                const linha = document.createElement("tr");
                linha.dataset.index = String(indice);
                linha.tabIndex = 0;
                if (this.selectedIndex === indice) {
                    linha.classList.add("is-selected");
                }

                if (this.options.showIndex) {
                    const celulaIndice = document.createElement("td");
                    celulaIndice.className = "col-index";
                    celulaIndice.textContent = String(indice + 1);
                    linha.appendChild(celulaIndice);
                }

                this.options.columns.forEach((coluna) => {
                    const celula = document.createElement("td");
                    const valor = item[coluna.key];
                    celula.textContent =
                        coluna.type === "date" ? formatarData(valor) : valor || "";
                    linha.appendChild(celula);
                });

                this.body.appendChild(linha);
            });

            if (this.empty) {
                this.empty.style.display = this.items.length ? "none" : "block";
            }

            this.atualizarHidden();
        }
    }

    function iniciarSidebar() {
        const botao = document.getElementById("sidebar-toggle");
        if (!botao) {
            return;
        }

        const ehMobile = () => window.matchMedia("(max-width: 900px)").matches;

        const atualizarEstado = () => {
            const expandido = ehMobile()
                ? document.body.classList.contains("sidebar-open")
                : !document.body.classList.contains("sidebar-collapsed");
            botao.setAttribute("aria-expanded", expandido ? "true" : "false");
        };

        botao.addEventListener("click", () => {
            if (ehMobile()) {
                document.body.classList.toggle("sidebar-open");
            } else {
                document.body.classList.toggle("sidebar-collapsed");
            }
            atualizarEstado();
        });

        document.querySelectorAll(".sidebar a").forEach((link) => {
            link.addEventListener("click", () => {
                if (ehMobile()) {
                    document.body.classList.remove("sidebar-open");
                }
                atualizarEstado();
            });
        });

        document.addEventListener("click", (evento) => {
            if (!ehMobile() || !document.body.classList.contains("sidebar-open")) {
                return;
            }
            const sidebar = document.getElementById("sidebar");
            if (sidebar.contains(evento.target) || botao.contains(evento.target)) {
                return;
            }
            document.body.classList.remove("sidebar-open");
            atualizarEstado();
        });

        window.addEventListener("resize", atualizarEstado);
        atualizarEstado();
    }

    function iniciarMensagens() {
        document.querySelectorAll(".message-close").forEach((botao) => {
            botao.addEventListener("click", () => {
                const mensagem = botao.closest(".message");
                if (mensagem) {
                    mensagem.remove();
                }
            });
        });
    }

    function iniciarTabelaResponsaveis() {
        const linhas = document.querySelectorAll(".selectable-row");
        const campoId = document.getElementById("id_responsavel_id");
        const campoNome = document.getElementById("id_nome");
        const campoSenha = document.getElementById("id_senha");
        const campoCoordenacao = document.getElementById("id_coordenacao");

        if (!linhas.length || !campoId) {
            return;
        }

        const limparSelecao = () => {
            linhas.forEach((linha) => linha.classList.remove("is-selected"));
            campoId.value = "";
            if (campoNome) {
                campoNome.value = "";
            }
            if (campoSenha) {
                campoSenha.value = "";
            }
        };

        const selecionar = (linha) => {
            if (linha.classList.contains("is-selected")) {
                limparSelecao();
                return;
            }
            linhas.forEach((item) => item.classList.remove("is-selected"));
            linha.classList.add("is-selected");
            campoId.value = linha.dataset.id;
            if (campoNome) {
                campoNome.value = linha.dataset.nome || "";
            }
            if (campoCoordenacao) {
                campoCoordenacao.value = linha.dataset.coordenacao || "";
            }
            if (campoSenha) {
                campoSenha.value = "";
                campoSenha.focus();
            }
        };

        linhas.forEach((linha) => {
            linha.addEventListener("click", () => selecionar(linha));
            linha.addEventListener("keydown", (evento) => {
                if (evento.key === "Enter" || evento.key === " ") {
                    evento.preventDefault();
                    selecionar(linha);
                }
            });
        });

        if (campoId.value) {
            const linhaSelecionada = Array.from(linhas).find(
                (linha) => linha.dataset.id === campoId.value
            );
            if (linhaSelecionada) {
                linhaSelecionada.classList.add("is-selected");
            }
        }
    }

    document.addEventListener("DOMContentLoaded", function () {
        iniciarSidebar();
        iniciarMensagens();
        iniciarTabelaResponsaveis();
    });

    window.LoteManager = LoteManager;
})();
