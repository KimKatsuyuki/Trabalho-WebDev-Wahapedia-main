/* Scripts comuns a todas as páginas. */
document.addEventListener("DOMContentLoaded", () => {
    // Modal de exclusão: recebe o nome e a URL da ficha do botão que o abriu
    const modal = document.getElementById("modalExcluir");
    if (modal) {
        modal.addEventListener("show.bs.modal", (evento) => {
            const botao = evento.relatedTarget;
            modal.querySelector("form").action = botao.dataset.acao;
            modal.querySelector("[data-nome-ficha]").textContent = botao.dataset.nome;
        });
    }

    // Mensagens de sucesso/informação somem sozinhas depois de alguns segundos
    document.querySelectorAll(".mensagens .alert-success, .mensagens .alert-info").forEach((alerta) => {
        setTimeout(() => bootstrap.Alert.getOrCreateInstance(alerta).close(), 6000);
    });
});
