const $ = (id) => document.getElementById(id);
const NOMES = { ok: "Normal", atencao: "Atenção", cheio: "Cheio", fora: "Fora do ar" };

const el = (tag, classe, texto) => {
  const e = document.createElement(tag);
  if (classe) e.className = classe;
  if (texto != null) e.textContent = texto;
  return e;
};

function cartao(p) {
  const li = el("li", p.situacao);
  li.append(el("h3", "", p.nome), el("strong", "", NOMES[p.situacao]));
  const radios = Object.entries(p.radios).map(([r, n]) => `${r}: ${n}`);
  li.append(el("p", "", radios.join("   ") || "Sem resposta"));
  const caiu = p.situacao === "fora" || !radios.length;
  const b = el("button", "", caiu ? "Voltar" : "Derrubar");
  b.type = "button";
  b.setAttribute("aria-label", `${b.textContent} ${p.nome}`);
  b.onclick = async () => {
    b.disabled = true;
    await fetch(`/api/simular/${encodeURIComponent(p.nome)}/${caiu ? "voltar" : "derrubar"}`, { method: "POST" });
  };
  li.append(b);
  return li;
}

function mostrar(d) {
  const fora = d.pontos.filter((p) => p.situacao === "fora").length;
  const cheios = d.pontos.filter((p) => p.situacao === "cheio").length;
  document.body.classList.toggle("alerta", fora > 0 || !!d.erro);
  $("resumo").textContent = d.erro
    ? "Parei de receber dados da rede"
    : fora
      ? `${fora} ${fora === 1 ? "ponto fora" : "pontos fora"} do ar`
      : cheios
        ? `Tudo no ar, ${cheios} ${cheios === 1 ? "ponto cheio" : "pontos cheios"}`
        : "Tudo no ar";
  $("hora").textContent = d.atualizado ? `Última leitura às ${d.atualizado}` : "";
  const foco = document.activeElement?.getAttribute("aria-label")?.split(" ").slice(1).join(" ");
  $("pontos").replaceChildren(...d.pontos.map(cartao));
  if (foco) [...document.querySelectorAll("#pontos button")].find((b) => b.getAttribute("aria-label").endsWith(foco))?.focus();
  $("eventos").replaceChildren(
    ...(d.eventos.length
      ? d.eventos.map((e) => el("li", e.para, `${e.hora}  ${e.ponto}: ${NOMES[e.de]} para ${NOMES[e.para]}`))
      : [el("li", "", "Nada mudou ainda.")]),
  );
}

async function ler() {
  try {
    const r = await fetch("/api/estado");
    if (!r.ok) throw new Error(r.status);
    mostrar(await r.json());
  } catch {
    document.body.classList.add("alerta");
    $("resumo").textContent = "O painel perdeu contato com o servidor";
  }
  setTimeout(ler, +document.body.dataset.intervalo);
}
ler();
