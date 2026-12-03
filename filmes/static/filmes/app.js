// Página que consome a API de filmes (fetch, sem recarregar a página).

const API = "/api/filmes/";

const lista = document.getElementById("lista");
const formulario = document.getElementById("formulario");
const mensagem = document.getElementById("mensagem");
const contador = document.getElementById("contador");
const botoesFiltro = document.querySelectorAll(".filtro");

let filmes = [];
let filtroAtual = "todos";

function mostrarErro(texto) {
    mensagem.textContent = texto || "";
    mensagem.classList.toggle("visivel", Boolean(texto));
}

function doisDigitos(numero) {
    return String(numero).padStart(2, "0");
}

function criarElemento(tag, classe, texto) {
    const el = document.createElement(tag);
    if (classe) el.className = classe;
    if (texto !== undefined) el.textContent = texto; // textContent: nada de HTML injetado
    return el;
}

async function carregarFilmes() {
    const resposta = await fetch(API);
    const dados = await resposta.json();
    filmes = dados.filmes;
    desenharLista();
}

function desenharLista() {
    const assistidos = filmes.filter((f) => f.assistido).length;
    contador.textContent =
        doisDigitos(filmes.length) + " filmes / " + doisDigitos(assistidos) + " vistos";

    const visiveis = filmes.filter((f) => {
        if (filtroAtual === "assistidos") return f.assistido;
        if (filtroAtual === "pendentes") return !f.assistido;
        return true;
    });

    lista.innerHTML = "";

    if (visiveis.length === 0) {
        lista.appendChild(criarElemento("li", "vazio", "Nenhum filme nesta sessão."));
        return;
    }

    visiveis.forEach((filme, posicao) => {
        const item = criarElemento("li", "filme" + (filme.assistido ? " assistido" : ""));

        item.appendChild(criarElemento("span", "filme-num", doisDigitos(posicao + 1)));

        const corpo = criarElemento("div", "filme-corpo");
        corpo.appendChild(criarElemento("h3", "filme-titulo", filme.titulo));
        corpo.appendChild(criarElemento("p", "filme-diretor", "de " + filme.diretor));
        item.appendChild(corpo);

        const status = criarElemento("div", "filme-status");
        status.appendChild(
            filme.assistido
                ? criarElemento("span", "carimbo", "Visto")
                : criarElemento("span", "fila", "Na fila")
        );
        item.appendChild(status);

        const meta = criarElemento("p", "filme-meta");
        meta.append(criarElemento("span", "", filme.genero));
        meta.append(criarElemento("span", "", String(filme.ano)));
        item.appendChild(meta);

        const acoes = criarElemento("div", "acoes");

        const botaoAssistido = criarElemento(
            "button",
            "btn-assistido",
            filme.assistido ? "Desmarcar visto" : "Marcar como visto"
        );
        botaoAssistido.type = "button";
        botaoAssistido.onclick = () => alterarAssistido(filme);

        const botaoExcluir = criarElemento("button", "btn-excluir", "Excluir");
        botaoExcluir.type = "button";
        botaoExcluir.onclick = () => excluirFilme(filme.id);

        acoes.append(botaoAssistido, botaoExcluir);
        item.appendChild(acoes);
        lista.appendChild(item);
    });
}

formulario.addEventListener("submit", async (evento) => {
    evento.preventDefault();

    const anoTexto = document.getElementById("ano").value;
    const novoFilme = {
        titulo: document.getElementById("titulo").value,
        diretor: document.getElementById("diretor").value,
        genero: document.getElementById("genero").value,
    };
    // Campo vazio não é enviado, para a API responder "obrigatório".
    if (anoTexto !== "") {
        novoFilme.ano = Number(anoTexto);
    }

    const resposta = await fetch(API, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(novoFilme),
    });

    if (resposta.status === 201) {
        mostrarErro("");
        formulario.reset();
        carregarFilmes();
    } else {
        const dados = await resposta.json();
        mostrarErro(dados.erro);
    }
});

async function alterarAssistido(filme) {
    const resposta = await fetch(API + filme.id + "/", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ assistido: !filme.assistido }),
    });
    if (!resposta.ok) {
        const dados = await resposta.json();
        mostrarErro(dados.erro);
    }
    carregarFilmes();
}

async function excluirFilme(id) {
    if (!confirm("Excluir este filme?")) {
        return;
    }
    const resposta = await fetch(API + id + "/", { method: "DELETE" });
    if (resposta.status !== 204) {
        const dados = await resposta.json();
        mostrarErro(dados.erro);
    }
    carregarFilmes();
}

for (const botao of botoesFiltro) {
    botao.addEventListener("click", () => {
        filtroAtual = botao.dataset.filtro;
        botoesFiltro.forEach((b) => b.classList.toggle("ativo", b === botao));
        desenharLista();
    });
}

carregarFilmes();
