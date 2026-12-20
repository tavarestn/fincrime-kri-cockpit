# Cockpit de KRIs e QA de PLD/FT

![tests](https://github.com/tavarestn/fincrime-kri-cockpit/actions/workflows/ci.yml/badge.svg)
![dados](https://img.shields.io/badge/dados-100%25%20fictícios-lightgrey)

**Os indicadores-chave de risco (KRIs) de uma área de prevenção à lavagem de dinheiro, cada um com
definição, fórmula, limites, dono e regra de escalonamento, e o QA de casos do mês com amostragem
estatística, rubrica com pesos e calibração entre revisores.**

> *English summary: a FinCrime KRI cockpit. Eight KRIs with definitions, thresholds, owners and escalation
> rules, plus monthly case QA: zero-failure attribute sampling, a weighted rubric with critical criteria and
> reviewer calibration with Cohen's kappa. Synthetic data; single-file HTML dashboard.*

**[Abrir o painel](https://tavarestn.github.io/fincrime-kri-cockpit/)**

![Painel](docs/screenshot.png)

## Por que existe

Um gráfico sem limite e sem dono não é um indicador: ninguém sabe quando agir nem quem age. Aqui cada KRI
vive num arquivo de configuração ([`library.yaml`](src/kri/library.yaml)) com tudo o que um comitê
pergunta, e a regra de escalonamento é a mesma para todos.

## Os 8 KRIs

| KRI | Indicador | Por que importa |
|---|---|---|
| 01 | Backlog de alertas com mais de 30 dias | Análise em até 45 dias (Circular BCB 3.978, art. 43) |
| 02 | Alertas fechados fora do prazo de 45 dias | Prazo regulatório de análise |
| 03 | Comunicações ao Coaf no prazo | Até o dia útil seguinte à decisão (art. 48, §2) |
| 04 | Conversão de alertas em comunicação | Conversão muito baixa indica regras mal calibradas |
| 05 | Erro crítico no QA de casos | Decisão errada ou sem fundamentação |
| 06 | Revisões de EDD vencidas | Clientes de alto risco pedem revisão mais frequente |
| 07 | Alertas de sanções sem tratamento em 24 h | Sanção exige bloqueio imediato |
| 08 | Falso positivo no screening | Fila de homônimos esconde o match real |

**Status:** verde, amarelo ou vermelho conforme os limites de cada KRI, sempre com ícone e texto além da cor.
**Escalonamento:** 2 meses seguidos no vermelho ou 3 fora do verde vão ao comitê. Um salto de mais de 50%
no mês gera alerta de tendência mesmo ainda no verde.

A base fictícia tem uma crise de propósito: uma regra nova lota a fila entre o 10º e o 13º mês. O painel
mostra o backlog subindo, a conversão caindo e o erro de QA aumentando, e registra os escalonamentos.

## QA de casos

- **Tamanho da amostra:** 59 casos por analista. Se nenhum tiver erro crítico, dá para afirmar com 95% de
  confiança que a taxa de erro crítico dele está abaixo de 5% (amostragem por atributos com zero falhas).
- **Rubrica:** 8 critérios com pesos; 3 são críticos (decisão correta, fundamentação, prazo). Um erro
  crítico reprova o caso, qualquer que seja a nota.
- **Calibração:** o kappa de Cohen mede quanto dois revisores concordam além do acaso. Abaixo de 0,6, o
  painel recomenda uma sessão de calibração.

Na base fictícia, o QA encontra os dois analistas com problema real (AN04 e AN09) e deixa os demais
dentro da tolerância.

## Rodar

```bash
git clone https://github.com/tavarestn/fincrime-kri-cockpit.git
cd fincrime-kri-cockpit
pip install -r requirements.txt
PYTHONPATH=src python -m kri.dashboard --out docs/index.html
pytest -q
```

Para usar com dados reais, troque [`data.py`](src/kri/data.py) por uma consulta ao seu banco que devolva
as mesmas colunas, e ajuste limites e donos no `library.yaml`.

---
Feito por **Antonio Tavares**: KYC, crimes financeiros, dados e automação com IA. Dados 100% fictícios.
