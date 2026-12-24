"""Servidor do painel: uma tarefa lê a rede, a página só consulta o resultado."""

import os
import threading
import time
from collections import deque
from datetime import datetime

from flask import Flask, jsonify, render_template

from painel.fonte import RedeInventada
from painel.regras import Limites, Vigia


def criar_app(fonte=None, intervalo: float | None = None, ler_sozinho: bool = True) -> Flask:
    app = Flask(__name__)
    fonte = fonte or RedeInventada()
    vigia = Vigia(
        Limites(
            atencao=int(os.getenv("PAINEL_ATENCAO", "25")),
            cheio=int(os.getenv("PAINEL_CHEIO", "30")),
        )
    )
    intervalo = intervalo or float(os.getenv("PAINEL_INTERVALO", "3"))
    trava = threading.Lock()
    estado = {"pontos": [], "atualizado": None, "erro": None}
    eventos: deque = deque(maxlen=20)

    def ler():
        with trava:
            try:
                pontos, novos = vigia.analisar(fonte.ler())
            except Exception as erro:  # a tela precisa dizer que parou de ler
                app.logger.exception("Falha ao ler a rede")
                estado["erro"] = type(erro).__name__
                return
            agora = datetime.now().strftime("%H:%M:%S")
            estado.update(pontos=pontos, atualizado=agora, erro=None)
            for evento in novos:
                eventos.appendleft({"hora": agora, **evento})

    def repetir():
        while True:
            ler()
            time.sleep(intervalo)

    app.ler = ler
    if ler_sozinho:
        threading.Thread(target=repetir, daemon=True).start()

    @app.get("/")
    def tela():
        return render_template("painel.html", intervalo=int(intervalo * 1000))

    @app.get("/api/estado")
    def api_estado():
        with trava:
            return jsonify({**estado, "eventos": list(eventos)})

    @app.post("/api/simular/<nome>/<acao>")
    def simular(nome, acao):
        """Só existe na demonstração. O painel nunca age na rede sozinho."""
        if not isinstance(fonte, RedeInventada) or acao not in ("derrubar", "voltar"):
            return jsonify(erro="não disponível"), 404
        if acao == "voltar":
            fonte.voltar(nome)
        elif not fonte.derrubar(nome):
            return jsonify(erro="ponto não existe"), 404
        return jsonify(ok=True)

    return app


if __name__ == "__main__":
    criar_app().run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")))
