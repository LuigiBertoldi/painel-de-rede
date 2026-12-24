"""Regras do painel. Não falam com a rede: recebem leituras e devolvem situações."""

from dataclasses import dataclass, field

OK, ATENCAO, CHEIO, FORA = "ok", "atencao", "cheio", "fora"
ORDEM = {FORA: 0, CHEIO: 1, ATENCAO: 2, OK: 3}


@dataclass(frozen=True)
class Limites:
    """Valores de exemplo. Cada rede precisa dos seus."""

    atencao: int = 25
    cheio: int = 30
    leituras_para_fora: int = 3


@dataclass(frozen=True)
class Leitura:
    nome: str
    no_ar: bool
    radios: dict = field(default_factory=dict)  # {"2.4G": 12, "5G": 20}


def situacao_do_radio(clientes: int, limites: Limites) -> str:
    if clientes >= limites.cheio:
        return CHEIO
    if clientes >= limites.atencao:
        return ATENCAO
    return OK


def situacao_do_ponto(leitura: Leitura, falhas_seguidas: int, limites: Limites) -> str:
    """O ponto vale o pior dos seus rádios, nunca a soma deles."""
    if falhas_seguidas >= limites.leituras_para_fora:
        return FORA
    if not leitura.no_ar:
        return ATENCAO
    radios = [situacao_do_radio(n, limites) for n in leitura.radios.values()]
    return min(radios, key=ORDEM.get, default=OK)


class Vigia:
    """Guarda as falhas seguidas e avisa só quando a situação muda."""

    def __init__(self, limites: Limites | None = None):
        self.limites = limites or Limites()
        self._falhas: dict[str, int] = {}
        self._antes: dict[str, str] = {}

    def analisar(self, leituras: list[Leitura]) -> tuple[list[dict], list[dict]]:
        pontos, eventos = [], []
        for item in leituras:
            falhas = 0 if item.no_ar else self._falhas.get(item.nome, 0) + 1
            self._falhas[item.nome] = falhas
            agora = situacao_do_ponto(item, falhas, self.limites)
            antes = self._antes.get(item.nome, OK)
            if agora != antes and (FORA in (agora, antes) or CHEIO in (agora, antes)):
                eventos.append({"ponto": item.nome, "de": antes, "para": agora})
            self._antes[item.nome] = agora
            pontos.append({"nome": item.nome, "situacao": agora, "radios": item.radios})
        pontos.sort(key=lambda p: (ORDEM[p["situacao"]], p["nome"]))
        return pontos, eventos
