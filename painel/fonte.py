"""De onde vêm as leituras.

A versão pública traz só uma rede inventada. Para usar com equipamentos de
verdade, crie outra classe com o método `ler` que devolva a mesma lista.
"""

import random

from .regras import Leitura

LUGARES = ["Recepção", "Auditório", "Cozinha", "Biblioteca", "Sala Azul", "Sala Verde", "Corredor A", "Corredor B"]


class RedeInventada:
    def __init__(self, semente: int | None = None):
        self._sorte = random.Random(semente)
        self._clientes = {n: {"2.4G": self._sorte.randint(2, 14), "5G": self._sorte.randint(6, 24)} for n in LUGARES}
        self._derrubados: set[str] = set()

    def ler(self) -> list[Leitura]:
        leituras = []
        for nome, radios in self._clientes.items():
            for radio in radios:
                radios[radio] = min(36, max(0, radios[radio] + self._sorte.randint(-2, 2)))
            no_ar = nome not in self._derrubados
            leituras.append(Leitura(nome, no_ar, dict(radios) if no_ar else {}))
        return leituras

    def derrubar(self, nome: str) -> bool:
        if nome not in self._clientes:
            return False
        self._derrubados.add(nome)
        return True

    def voltar(self, nome: str) -> None:
        self._derrubados.discard(nome)
