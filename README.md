# Painel de rede

Mostra em uma tela se os pontos de Wi-Fi estão no ar e se algum está cheio. Feito para ficar aberto em uma TV: o problema aparece primeiro e muda a cor do topo.

![Painel com um ponto fora do ar no topo da lista](painel.png)

A rede desta versão é inventada. Dá para derrubar um ponto pelo botão e ver o aviso aparecer. O painel que uso no trabalho é outro código e fica privado.

## Como funciona

```mermaid
flowchart LR
  F["Fonte<br>lê os pontos de Wi-Fi"] -->|a cada 3 s| V["Vigia<br>compara com a leitura anterior"]
  V --> S["Situação de cada ponto<br>fora, cheio, atenção ou ok"]
  V -->|só quando muda| E["Lista de avisos"]
  S --> A["/api/estado"]
  E --> A
  A --> T["Tela na TV"]
  F -.->|leitura falhou| X["A tela avisa que parou"]
```

## Decisões

| Decisão | Motivo |
| --- | --- |
| Conta clientes por rádio, não por ponto | 20 no 2.4G e 20 no 5G é normal. 40 em um rádio só não é |
| Só diz "fora do ar" depois de 3 leituras com falha | Uma leitura perdida não vira alarme falso |
| Avisa só quando a situação muda | O mesmo problema não enche a lista |
| Regras separadas da rede | Dá para testar sem nenhum equipamento |
| Se a leitura parar, a tela avisa | Painel congelado parece rede normal |
| Não existe ação automática na rede | Quem decide é uma pessoa |

## Rodar

```sh
pip install -r requirements.txt
python app.py
```

Abra http://127.0.0.1:5000. Os limites mudam por variável: `PAINEL_ATENCAO`, `PAINEL_CHEIO` e `PAINEL_INTERVALO`.

## Testes

```sh
python -m pytest
```

## Usar com equipamentos de verdade

Crie uma classe com o método `ler`, que devolve uma lista de `Leitura`, e passe para `criar_app`. O exemplo está em `painel/fonte.py`. Antes de abrir para outras máquinas, coloque login e um servidor de produção na frente.

## In English

A Flask dashboard that shows whether Wi-Fi access points are up or crowded. It counts clients per radio and waits for three failed readings before raising an alarm. This public version uses an invented network.

Feito com apoio do Claude.
