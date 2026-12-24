from app import criar_app
from painel.fonte import RedeInventada
from painel.regras import ATENCAO, CHEIO, FORA, OK, Leitura, Limites, Vigia, situacao_do_ponto

L = Limites()


def test_conta_por_radio_e_nao_pela_soma():
    # 40 clientes no total, mas nenhum rádio passou do limite
    assert situacao_do_ponto(Leitura("A", True, {"2.4G": 20, "5G": 20}), 0, L) == OK
    assert situacao_do_ponto(Leitura("A", True, {"2.4G": 2, "5G": 30}), 0, L) == CHEIO
    assert situacao_do_ponto(Leitura("A", True, {"2.4G": 2, "5G": 25}), 0, L) == ATENCAO


def test_so_diz_que_caiu_depois_de_tres_falhas():
    vigia, caiu = Vigia(L), [Leitura("A", False)]
    vigia.analisar([Leitura("A", True, {"5G": 5})])
    assert vigia.analisar(caiu)[1] == []
    assert vigia.analisar(caiu)[1] == []
    pontos, eventos = vigia.analisar(caiu)
    assert pontos[0]["situacao"] == FORA
    assert eventos == [{"ponto": "A", "de": ATENCAO, "para": FORA}]
    assert vigia.analisar(caiu)[1] == []  # não repete o aviso


def test_uma_falha_isolada_nao_acumula():
    vigia = Vigia(L)
    for no_ar in (False, False, True, False, False):
        pontos, _ = vigia.analisar([Leitura("A", no_ar)])
    assert pontos[0]["situacao"] == ATENCAO


def test_avisa_quando_volta():
    vigia = Vigia(L)
    for _ in range(3):
        vigia.analisar([Leitura("A", False)])
    assert vigia.analisar([Leitura("A", True)])[1] == [{"ponto": "A", "de": FORA, "para": OK}]


def test_problema_aparece_primeiro():
    pontos, _ = Vigia(L).analisar([Leitura("A", True, {"5G": 1}), Leitura("B", True, {"5G": 33})])
    assert [p["nome"] for p in pontos] == ["B", "A"]


def test_api_mostra_queda_simulada():
    app = criar_app(RedeInventada(1), ler_sozinho=False)
    web = app.test_client()
    assert web.post("/api/simular/Recepção/derrubar").status_code == 200
    assert web.post("/api/simular/Nada/derrubar").status_code == 404
    for _ in range(3):
        app.ler()
    dados = web.get("/api/estado").get_json()
    assert dados["pontos"][0] == {"nome": "Recepção", "situacao": FORA, "radios": {}}
    assert dados["eventos"][0]["para"] == FORA


def test_tela_avisa_quando_a_fonte_quebra():
    class Quebrada:
        def ler(self):
            raise TimeoutError

    app = criar_app(Quebrada(), ler_sozinho=False)
    app.ler()
    assert app.test_client().get("/api/estado").get_json()["erro"] == "TimeoutError"
