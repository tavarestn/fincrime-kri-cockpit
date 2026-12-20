"""Single-file HTML cockpit: one card per KRI with sparkline, status, limits and owner; escalations; QA.

    python -m kri.dashboard --out docs/index.html
"""
from __future__ import annotations

import argparse
import html
from pathlib import Path

import numpy as np

from . import data, engine, qa

COL = {"verde": "#0d7a3e", "amarelo": "#b07a00", "vermelho": "#c8302c"}
ICON = {"verde": "●", "amarelo": "▲", "vermelho": "■"}
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def br(v) -> str:
    return f"{float(v):.1f}".replace(".", ",")


def spark(values, k, w=260, h=60):
    lo = min(min(values), k["green"], k["red"])
    hi = max(max(values), k["green"], k["red"])
    pad = (hi - lo) * 0.1 or 1
    lo, hi = lo - pad, hi + pad
    x = lambda i: 4 + i * (w - 8) / (len(values) - 1)  # noqa: E731
    y = lambda v: h - 4 - (v - lo) * (h - 8) / (hi - lo)  # noqa: E731
    pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(values))
    lines = "".join(f'<line x1="0" x2="{w}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="{c}" stroke-dasharray="3 3" stroke-width="1"/>'
                    for t, c in ((k["green"], COL["verde"]), (k["red"], COL["vermelho"])))
    last = f'<circle cx="{x(len(values) - 1):.1f}" cy="{y(values[-1]):.1f}" r="4" fill="#191919"/>'
    return f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}" role="img" aria-label="tendência">{lines}' \
           f'<polyline fill="none" stroke="#257de0" stroke-width="2" points="{pts}"/>{last}</svg>'


def build() -> str:
    d = data.generate()
    lib = engine.load_library()
    s = engine.compute(d, lib)
    last = engine.latest(s).set_index("kri")
    m = d.month.max()
    e = html.escape
    cards = []
    for k in lib:
        g = s[s.kri == k["id"]]
        r = last.loc[k["id"]]
        flags = []
        if r.escalate:
            flags.append("<b>escalar ao comitê</b>")
        if r.jump:
            flags.append("salto de mais de 50% no mês")
        lim = (f"verde abaixo de {br(k['green'])}%, vermelho a partir de {br(k['red'])}%" if k["direction"] == "up"
               else f"verde acima de {br(k['green'])}%, vermelho a partir de {br(k['red'])}% para baixo")
        cards.append(f"""<div class="card"><div class="top"><span class="id">{k['id']}</span>
<span class="st" style="color:{COL[r.status]}">{ICON[r.status]} {r.status}</span></div>
<h3>{e(k['name'])}</h3><div class="val">{br(r.value)}%</div>{spark(list(g.value), k)}
<p class="lim">{e(lim)}</p><p class="def">{e(k['definition'])}</p>
<p class="own">Dono: {e(k['owner'])} · {e(k['why'])}</p>{"<p class='flag'>" + " · ".join(flags) + "</p>" if flags else ""}</div>""")
    hist = s[s.escalate].sort_values("month")
    esc_rows = "".join(f"<tr><td>{MESES[x.month.month - 1]}/{x.month.year}</td><td>{x.kri}</td><td>{e(x['name'])}</td>"
                       f"<td>{ICON[x.status]} {x.status}</td><td>{br(x.value)}%</td></tr>" for _, x in hist.iterrows())
    q = qa.simulate_month()
    qa_tab = qa.by_analyst(q)
    qa_rows = "".join(f"<tr><td>{x.analyst}</td><td>{x.cases}</td><td>{br(x.mean_score)}</td><td>{x.critical_cases}</td>"
                      f"<td>{'⚠ ' if x.critical_cases else ''}{e(x.conclusion)}</td></tr>" for _, x in qa_tab.iterrows())
    rng = np.random.default_rng(4)
    a = rng.random(80) > 0.2
    b = np.where(rng.random(80) < 0.9, a, ~a)
    kap = qa.kappa(list(a), list(b))
    rub = "".join(f"<tr><td>{e(c)}</td><td>{w}</td><td>{'sim' if crit else 'não'}</td></tr>" for c, w, crit in qa.RUBRIC)
    counts = last.status.value_counts()
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cockpit de KRIs de PLD</title><style>
body{{font:14px/1.5 system-ui,sans-serif;color:#191919;background:#f6f6f4;margin:0}}main{{max-width:1180px;margin:0 auto;padding:24px 16px}}
h1{{margin:0;font-size:26px}}.sub{{color:#666}}h2{{margin:32px 0 10px;font-size:18px}}
.sum{{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0}}.sum div{{background:#fff;border-radius:10px;padding:10px 16px}}.sum b{{font-size:22px;display:block}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px}}
.card{{background:#fff;border-radius:10px;padding:14px}}.top{{display:flex;justify-content:space-between;font-size:12px}}.id{{color:#666}}
.st{{font-weight:700;text-transform:uppercase}}h3{{font-size:14px;margin:6px 0 2px}}.val{{font-size:26px;font-weight:800}}
.lim,.def,.own{{margin:4px 0;font-size:12px;color:#555}}.flag{{margin:6px 0 0;font-size:12px;color:#c8302c}}
table{{border-collapse:collapse;width:100%;background:#fff;border-radius:10px;overflow:hidden;font-size:13px}}td,th{{padding:6px 10px;border-bottom:1px solid #eee;text-align:left}}
.note{{font-size:12px;color:#666}}</style></head><body><main>
<p class="sub">Dados fictícios · referência {MESES[m.month - 1]}/{m.year}</p><h1>Cockpit de KRIs de PLD/FT</h1>
<p class="sub">Indicadores-chave de risco com limites, dono e regra de escalonamento, e o QA de casos do mês.</p>
<div class="sum"><div><b>{counts.get('verde', 0)}</b>● verdes</div><div><b>{counts.get('amarelo', 0)}</b>▲ amarelos</div>
<div><b>{counts.get('vermelho', 0)}</b>■ vermelhos</div><div><b>{int(last.escalate.sum())}</b>para escalar agora</div></div>
<div class="grid">{''.join(cards)}</div>
<p class="note">Linhas tracejadas: limite verde e limite vermelho. Ponto preto: mês atual. Regra de escalonamento:
2 meses seguidos no vermelho ou 3 fora do verde vão ao comitê; salto de mais de 50% no mês gera alerta de tendência.</p>
<h2>Histórico de escalonamentos</h2><table><tr><th>Mês</th><th>KRI</th><th>Indicador</th><th>Status</th><th>Valor</th></tr>{esc_rows}</table>
<h2>QA de casos do mês</h2><p class="note">Amostra de {qa.sample_size()} casos por analista: se nenhum tiver erro crítico,
dá para afirmar com 95% de confiança que a taxa de erro crítico do analista está abaixo de 5%.</p>
<table><tr><th>Analista</th><th>Casos</th><th>Nota média</th><th>Casos com erro crítico</th><th>Conclusão</th></tr>{qa_rows}</table>
<h2>Rubrica de QA</h2><table><tr><th>Critério</th><th>Peso</th><th>Crítico</th></tr>{rub}</table>
<p class="note">Calibração entre revisores: em 80 casos revisados por duas pessoas, o kappa de Cohen foi {str(round(kap, 2)).replace('.', ',')}. {"Acima de 0,6, a concordância costuma ser considerada boa." if kap >= 0.6 else "Abaixo de 0,6: os revisores estão julgando de formas diferentes, e o próximo passo é uma sessão de calibração com casos comentados."}</p></main></body></html>"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs/index.html")
    a = ap.parse_args()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(build(), encoding="utf-8")
    print("escrito", a.out)
