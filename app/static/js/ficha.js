/*
 * Ficha interativa de Daggerheart.
 *
 * Usado em duas páginas:
 *  - fichas/nova.html  -> filtra subclasses e mostra o resumo da classe escolhida;
 *  - fichas/ficha.html -> além disso: contadores, marcadores clicáveis, Dados de
 *    Dualidade, cálculo de dano e salvamento sem recarregar a página (fetch).
 */
(() => {
    "use strict";

    const elDados = document.getElementById("dados-livro");
    if (!elDados) return;
    const LIVRO = JSON.parse(elDados.textContent);

    const $ = (seletor, raiz = document) => raiz.querySelector(seletor);
    const $$ = (seletor, raiz = document) => Array.from(raiz.querySelectorAll(seletor));
    const inteiro = (valor, padrao = 0) => {
        const n = parseInt(valor, 10);
        return Number.isNaN(n) ? padrao : n;
    };
    const limitar = (n, min, max) => Math.min(max, Math.max(min, n));
    const sinal = (n) => (n >= 0 ? `+${n}` : `−${Math.abs(n)}`);

    const selClasse = $("[data-classe]");
    const selSubclasse = $("[data-subclasse]");
    const selAncestralidade = $("[data-ancestralidade]");
    const selComunidade = $("[data-comunidade]");
    const form = document.getElementById("ficha"); // só existe na ficha completa

    // ------------------------------------------------------------------
    // Painel com as informações do livro (classe, ancestralidade, comunidade)
    // ------------------------------------------------------------------
    function preencher(chave, valor, comoHtml = false) {
        $$(`[data-info="${chave}"]`).forEach((el) => {
            if (comoHtml) el.innerHTML = valor || ""; // conteúdo vem do banco, não do usuário
            else el.textContent = valor ?? "—";
        });
    }

    function classeAtual() {
        return selClasse ? LIVRO.classes[selClasse.value] : null;
    }

    function subclasseAtual() {
        const classe = classeAtual();
        if (!classe || !selSubclasse) return null;
        return classe.subclasses.find((s) => String(s.id) === selSubclasse.value) || null;
    }

    function atualizarSubclasses() {
        const classe = classeAtual();
        if (!classe || !selSubclasse) return;
        const selecionada = selSubclasse.value;
        selSubclasse.innerHTML = "";
        classe.subclasses.forEach((s) => {
            const opcao = new Option(s.nome, s.id);
            selSubclasse.add(opcao);
        });
        const aindaValida = classe.subclasses.some((s) => String(s.id) === selecionada);
        selSubclasse.value = aindaValida ? selecionada : String(classe.subclasses[0]?.id ?? "");
    }

    function atualizarPainelClasse() {
        const classe = classeAtual();
        if (!classe) return;
        const sub = subclasseAtual();
        preencher("classe-nome", classe.nome);
        preencher("dominios", classe.dominios);
        preencher("evasao", classe.evasao);
        preencher("pv", classe.pontos_vida);
        preencher("conjuracao", sub?.atributo_conjuracao || "—");
        preencher("esperanca", classe.habilidade_esperanca, true);
        $$('[data-info="classe-link"]').forEach((a) => {
            a.href = `/classes/${classe.slug}`;
        });

        // Destaca o atributo de conjuração da subclasse na ficha
        $$("[data-atributo]").forEach((el) => {
            const ehConjuracao = sub && el.dataset.nome === sub.atributo_conjuracao;
            el.classList.toggle("conjuracao", Boolean(ehConjuracao));
            $(".selo-conjuracao", el).hidden = !ehConjuracao;
        });

        // Cabeçalho da ficha
        const espClasse = $('[data-espelho="classe"]');
        const espSub = $('[data-espelho="subclasse"]');
        if (espClasse) espClasse.textContent = classe.nome;
        if (espSub) espSub.textContent = sub ? `(${sub.nome})` : "";
    }

    function atualizarPainelAncestralidade() {
        if (!selAncestralidade) return;
        const anc = LIVRO.ancestralidades[selAncestralidade.value];
        if (!anc) return;
        preencher("ancestralidade-nome", anc.nome);
        const html = anc.habilidades
            .map((h) => `<p class="mb-1"><strong>${h.nome}</strong></p>${h.html}`)
            .join("");
        preencher("ancestralidade", html, true);
    }

    function atualizarPainelComunidade() {
        if (!selComunidade) return;
        const com = LIVRO.comunidades[selComunidade.value];
        if (!com) return;
        preencher("comunidade-nome", com.nome);
        preencher("comunidade", com.habilidade_html, true);
    }

    if (selClasse) {
        selClasse.addEventListener("change", () => {
            atualizarSubclasses();
            atualizarPainelClasse();
        });
        atualizarSubclasses();
    }
    selSubclasse?.addEventListener("change", atualizarPainelClasse);
    selAncestralidade?.addEventListener("change", atualizarPainelAncestralidade);
    selComunidade?.addEventListener("change", atualizarPainelComunidade);
    atualizarPainelClasse();
    atualizarPainelAncestralidade();
    atualizarPainelComunidade();

    if (!form) return; // daqui pra baixo, só a ficha completa

    // ------------------------------------------------------------------
    // Estado "alterações não salvas"
    // ------------------------------------------------------------------
    const status = $("[data-status]");
    const botaoSalvar = $("[data-botao-salvar]");
    let alterada = false;

    function marcarAlterada() {
        if (alterada) return;
        alterada = true;
        status.textContent = "Alterações não salvas";
        status.className = "status-salvamento pendente";
    }

    form.addEventListener("input", marcarAlterada);
    form.addEventListener("change", marcarAlterada);
    window.addEventListener("beforeunload", (evento) => {
        if (alterada) {
            evento.preventDefault();
            evento.returnValue = "";
        }
    });

    function campo(nome) {
        return form.elements.namedItem(nome);
    }

    function definir(nome, valor) {
        const entrada = campo(nome);
        if (!entrada) return;
        entrada.value = valor;
        entrada.dispatchEvent(new Event("input", { bubbles: true }));
    }

    // ------------------------------------------------------------------
    // Contadores (− / +)
    // ------------------------------------------------------------------
    $$(".btn-passo").forEach((botao) => {
        botao.addEventListener("click", () => {
            const entrada = document.getElementById(botao.dataset.alvo);
            const min = inteiro(entrada.min, -Infinity);
            const max = inteiro(entrada.max, Infinity);
            const novo = limitar(inteiro(entrada.value) + inteiro(botao.dataset.passo), min, max);
            entrada.value = novo;
            entrada.dispatchEvent(new Event("input", { bubbles: true }));
        });
    });

    // Espelha nome e nível no cabeçalho
    $$("[data-espelhar]").forEach((entrada) => {
        entrada.addEventListener("input", () => {
            const alvo = $(`[data-espelho="${entrada.dataset.espelhar}"]`);
            if (alvo) alvo.textContent = entrada.value || "—";
        });
    });

    // ------------------------------------------------------------------
    // Trilhas de marcadores clicáveis
    // ------------------------------------------------------------------
    const trilhas = $$("[data-trilha]").map((el) => {
        const marcado = document.getElementById(el.dataset.marcado);
        const maximoEl = el.dataset.maximo ? document.getElementById(el.dataset.maximo) : null;
        const ehArmadura = el.dataset.estilo === "armadura";
        const maximo = () => {
            if (ehArmadura) return inteiro(campo("armadura").value);
            return maximoEl ? inteiro(maximoEl.value, 1) : inteiro(el.dataset.maximoFixo);
        };

        // Sem JS os campos numéricos ficam visíveis; com JS escondemos o "marcado"
        marcado.closest(".trilha-entradas").classList.add("com-js");

        function desenhar() {
            const max = maximo();
            const atual = limitar(inteiro(marcado.value), 0, max);
            if (inteiro(marcado.value) !== atual) marcado.value = atual;
            const espacos = $("[data-espacos]", el);
            espacos.innerHTML = "";
            for (let i = 1; i <= max; i += 1) {
                const botao = document.createElement("button");
                botao.type = "button";
                botao.className = "espaco" + (i <= atual ? " marcado" : "");
                botao.setAttribute("aria-pressed", i <= atual);
                botao.setAttribute("aria-label", `${i} de ${max}`);
                botao.addEventListener("click", () => {
                    const novo = inteiro(marcado.value) === i ? i - 1 : i;
                    marcado.value = novo;
                    marcado.dispatchEvent(new Event("input", { bubbles: true }));
                    desenhar();
                });
                espacos.appendChild(botao);
            }
            if (max === 0) espacos.innerHTML = '<span class="texto-discreto small">Sem espaços.</span>';
            $("[data-contagem]", el).textContent = `${atual}/${max}`;
        }

        marcado.addEventListener("input", desenhar);
        maximoEl?.addEventListener("input", desenhar);
        if (ehArmadura) campo("armadura").addEventListener("input", desenhar);
        desenhar();
        return { campo: marcado.name, desenhar, maximo };
    });

    function ajustarTrilha(nome, delta) {
        const trilha = trilhas.find((t) => t.campo === nome);
        if (!trilha) return 0;
        const antes = inteiro(campo(nome).value);
        const depois = limitar(antes + delta, 0, trilha.maximo());
        definir(nome, depois);
        return depois - antes;
    }

    // ------------------------------------------------------------------
    // Receber dano: compara com os limiares e marca PV
    // ------------------------------------------------------------------
    const caixaDano = $("[data-receber-dano]");
    $("[data-aplicar-dano]", caixaDano).addEventListener("click", () => {
        const valor = inteiro($("#valor-dano").value);
        const saida = $("[data-resultado-dano]", caixaDano);
        if (valor <= 0) {
            saida.textContent = "Informe um valor de dano maior que zero.";
            return;
        }
        const moderado = inteiro(campo("limiar_moderado").value);
        const grave = inteiro(campo("limiar_grave").value);
        let pv = 1;
        let gravidade = "leve";
        if (valor >= grave) { pv = 3; gravidade = "grave"; }
        else if (valor >= moderado) { pv = 2; gravidade = "moderado"; }

        let nota = "";
        if ($("#usar-armadura").checked) {
            if (ajustarTrilha("armadura_marcada", 1) === 1) {
                pv -= 1;
                nota = " (1 reduzido pela armadura)";
            } else {
                nota = " (sem espaços de armadura livres)";
            }
        }
        const marcados = ajustarTrilha("pv_marcados", pv);
        let texto = `Dano ${gravidade}: ${marcados} PV marcado${marcados === 1 ? "" : "s"}${nota}.`;
        const trilhaPv = trilhas.find((t) => t.campo === "pv_marcados");
        if (inteiro(campo("pv_marcados").value) >= trilhaPv.maximo()) {
            texto += " Todos os PV estão marcados: faça um movimento de morte!";
        }
        saida.textContent = texto;
        $("#valor-dano").value = "";
        $("#usar-armadura").checked = false;
    });

    // ------------------------------------------------------------------
    // Dados de Dualidade (2d12: Esperança e Medo)
    // ------------------------------------------------------------------
    const painelResultado = $("[data-resultado-rolagem]");
    const historico = $("[data-historico]");

    function dado(lados) {
        const buffer = new Uint32Array(1);
        crypto.getRandomValues(buffer);
        return (buffer[0] % lados) + 1;
    }

    function rolar(chave) {
        const nomeAtributo = chave ? $(`[data-atributo="${chave}"]`).dataset.nome : "Sem atributo";
        const modificador = chave ? inteiro(campo(chave).value) : 0;
        const bonus = inteiro($("#bonus-rolagem").value);
        const tipo = inteiro($("#tipo-rolagem").value);

        const esperanca = dado(12);
        const medo = dado(12);
        const d6 = tipo !== 0 ? dado(6) : 0;
        const total = esperanca + medo + modificador + bonus + tipo * d6;

        let resultado;
        let classe;
        let efeito;
        if (esperanca === medo) {
            resultado = "Sucesso crítico!";
            classe = "critico";
            const ganhou = ajustarTrilha("esperanca", 1);
            const limpou = -ajustarTrilha("fadiga_marcada", -1);
            efeito = `+${ganhou} Esperança, −${limpou} Fadiga`;
        } else if (esperanca > medo) {
            resultado = "com Esperança";
            classe = "esperanca";
            const ganhou = ajustarTrilha("esperanca", 1);
            efeito = ganhou ? "+1 Esperança" : "Esperança já está no máximo";
        } else {
            resultado = "com Medo";
            classe = "medo";
            efeito = "o mestre ganha 1 Ponto de Medo";
        }

        const partes = [`Esperança ${esperanca}`, `Medo ${medo}`];
        if (chave) partes.push(`${nomeAtributo} ${sinal(modificador)}`);
        if (bonus) partes.push(`bônus ${sinal(bonus)}`);
        if (tipo === 1) partes.push(`vantagem +${d6}`);
        if (tipo === -1) partes.push(`desvantagem −${d6}`);

        painelResultado.className = `resultado-rolagem ${classe} rolando`;
        painelResultado.innerHTML = `
            <div class="dados-par">
                <span class="dado dado-esperanca" title="Dado de Esperança">${esperanca}</span>
                <span class="dado dado-medo" title="Dado de Medo">${medo}</span>
                <span class="total-rolagem">${total}</span>
            </div>
            <p class="desfecho mb-1"><strong></strong></p>
            <p class="detalhe mb-0 small"></p>`;
        // Texto via textContent (contém o nome do atributo)
        const desfecho = classe === "critico" ? resultado : `${total} ${resultado}`;
        $(".desfecho strong", painelResultado).textContent = desfecho;
        $(".detalhe", painelResultado).textContent = `${partes.join(" · ")} — ${efeito}`;
        setTimeout(() => painelResultado.classList.remove("rolando"), 450);

        const item = document.createElement("li");
        item.className = classe;
        item.textContent = `${nomeAtributo}: ${desfecho}`;
        historico.prepend(item);
        while (historico.children.length > 6) historico.lastElementChild.remove();

        // Em telas pequenas o painel fica no fim da página: mostra um aviso flutuante
        if (!visivel(painelResultado)) avisoFlutuante(`${nomeAtributo}: ${desfecho} (${efeito})`, classe);
    }

    function visivel(el) {
        const r = el.getBoundingClientRect();
        return r.top >= 0 && r.bottom <= window.innerHeight;
    }

    let temporizadorAviso;
    function avisoFlutuante(texto, classe) {
        let aviso = $(".aviso-rolagem");
        if (!aviso) {
            aviso = document.createElement("div");
            aviso.className = "aviso-rolagem";
            aviso.setAttribute("role", "status");
            document.body.appendChild(aviso);
        }
        aviso.textContent = texto;
        aviso.dataset.tipo = classe;
        aviso.classList.add("visivel");
        clearTimeout(temporizadorAviso);
        temporizadorAviso = setTimeout(() => aviso.classList.remove("visivel"), 4000);
    }

    $$("[data-rolar]").forEach((botao) => {
        botao.addEventListener("click", () => rolar(botao.dataset.rolar));
    });

    // ------------------------------------------------------------------
    // Salvar sem recarregar a página
    // ------------------------------------------------------------------
    function limparErros() {
        $$(".is-invalid", form).forEach((el) => el.classList.remove("is-invalid"));
        $$("[data-erro-de]", form).forEach((el) => el.remove());
    }

    function mostrarErros(erros) {
        Object.entries(erros).forEach(([nome, mensagens]) => {
            const entrada = campo(nome);
            if (!entrada || !entrada.classList) return;
            entrada.classList.add("is-invalid");
            const aviso = document.createElement("div");
            aviso.className = "invalid-feedback d-block";
            aviso.dataset.erroDe = nome;
            aviso.textContent = mensagens.join(" ");
            const contador = entrada.closest(".contador, .trilha");
            (contador || entrada.parentElement).appendChild(aviso);
        });
        const primeiro = $(".is-invalid", form);
        primeiro?.scrollIntoView({ behavior: "smooth", block: "center" });
    }

    async function salvar() {
        botaoSalvar.disabled = true;
        botaoSalvar.textContent = "Salvando…";
        status.className = "status-salvamento";
        try {
            const resposta = await fetch(form.action, {
                method: "POST",
                body: new FormData(form),
                headers: { "X-Requested-With": "XMLHttpRequest", Accept: "application/json" },
            });
            const dados = await resposta.json();
            limparErros();
            if (dados.ok) {
                alterada = false;
                status.textContent = `Salva às ${dados.salvo_em}`;
                status.className = "status-salvamento salvo";
            } else {
                status.textContent = dados.mensagem || "Não foi possível salvar.";
                status.className = "status-salvamento erro";
                if (dados.erros) mostrarErros(dados.erros);
            }
        } catch (erro) {
            console.error(erro);
            status.textContent = "Sem conexão. Tente salvar de novo.";
            status.className = "status-salvamento erro";
        } finally {
            botaoSalvar.disabled = false;
            botaoSalvar.textContent = "Salvar ficha";
        }
    }

    form.addEventListener("submit", (evento) => {
        evento.preventDefault();
        salvar();
    });

    document.addEventListener("keydown", (evento) => {
        if ((evento.ctrlKey || evento.metaKey) && evento.key.toLowerCase() === "s") {
            evento.preventDefault();
            salvar();
        }
    });
})();
