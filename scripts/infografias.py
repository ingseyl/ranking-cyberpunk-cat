"""Infografías de la web pública (infografia.html del mes e historic.html) desde la salida de ranking.py.

Uso:  python3 -I infografias.py DIR_SALIDA_RANKING DIR_REPO MES FECHA_DATOS
  MES = mes de la infografía (p. ej. 2026-12); FECHA_DATOS = dd/mm/aaaa que sale al pie.
Reutiliza la cabecera (<head>) y el script de escalado de los .html que ya hay en DIR_REPO.
"""
import collections
import json
import os
import sys

OUT, REPO, MES, FDATOS = sys.argv[1:5]
MIN = 5
R = json.load(open(os.path.join(OUT, "ranking.json"), encoding="utf-8"))["rows"]
P = json.load(open(os.path.join(OUT, "participaciones.json"), encoding="utf-8"))["rows"]
RES = json.load(open(os.path.join(OUT, "resumen.json"), encoding="utf-8"))["rows"][0]
ULT = RES["ultimo_torneo"]
MES_CA = ["gener", "febrer", "març", "abril", "maig", "juny", "juliol", "agost", "setembre", "octubre", "novembre", "desembre"]
ABR = ["Gen.", "Febr.", "Març", "Abr.", "Maig", "Juny", "Jul.", "Ag.", "Set.", "Oct.", "Nov.", "Des."]
nom = lambda m: MES_CA[int(m[5:]) - 1]
abr = lambda m: ABR[int(m[5:]) - 1]
de = lambda m: ("de l'" if nom(m)[0] in "aeiou" else "del ") + nom(m)
parcial_ult = int(ULT[8:]) < 28  # el último mes con torneos aún no ha acabado
parcial = parcial_ult and ULT[:7] == MES
fins = f"fins al {ULT[8:]}/{ULT[5:7]}"
esc = lambda s: str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def ordinal(n):
    return f"{n}{ {1: 'r', 2: 'n', 3: 'r', 4: 't'}.get(n, 'è') }"


def rec(r):
    return f"{r['v']}-{r['d']}" + (f"-{r['e']}" if r["e"] else "")


def ranking(amb):
    ok = [r for r in R if r["amb"] == amb and r["partidos"] >= MIN]
    return sorted(ok, key=lambda r: (-r["rating"], -r["partidos"], r["jugador"].lower()))


def cifras(pp):
    return {"t": len({p["id"] for p in pp}), "j": len({p["jugador"] for p in pp}),
            "s": len({p["id"] for p in pp if p["showdown"]}), "b": len({p["tienda"] for p in pp})}


def plantilla(path):
    s = open(path, encoding="utf-8").read()
    return s[:s.find("<body>")], s[s.rfind("<script>"):]


def caja(valor, texto, pad="16px 18px", fs=46, ts=17):
    return f"""    <div style="border: 1px solid #2A2A36; background: #14141C; padding: {pad}; display: flex; flex-direction: column; gap: 2px">
      <div style="font-family: Oxanium, sans-serif; font-weight: 700; font-size: {fs}px; line-height: 1; color: #FCEE0A">{valor}</div>
      <div style="font-size: {ts}px; color: #B4B4C2">{texto}</div>
    </div>"""


def cabecera(titulo, sub, gap=22):
    return f"""<div style="width: 1080px; height: 1920px; box-sizing: border-box; padding: 60px 64px 48px; background: #0B0B10; color: #F2F2F5; font-family: Inter, system-ui, sans-serif; display: flex; flex-direction: column; gap: {gap}px; overflow: hidden">

  <div style="display: flex; flex-direction: column; gap: 6px">
    <div style="display: flex; align-items: center; gap: 12px">
      <div style="width: 40px; height: 6px; background: #FCEE0A"></div>
      <div style="font-family: Oxanium, sans-serif; font-weight: 700; font-size: 20px; letter-spacing: 4px; color: #FCEE0A">CYBERPUNK TCG · CATALUNYA</div>
    </div>
    <h1 style="margin: 0; font-family: Oxanium, sans-serif; font-weight: 800; font-size: 72px; line-height: 1.05; letter-spacing: -1px">{titulo}</h1>
    <div style="font-family: Oxanium, sans-serif; font-weight: 700; font-size: 30px; color: #00E5F0">{sub}</div>
  </div>
"""


def pagina(head, cola, enlaces, cuerpo):
    return f"""{head}<body>
{enlaces}
<div id="caixa" style="margin:0 auto;overflow:hidden">
<div class="escala" id="esc">

{cuerpo}
</div>
</div>
</div>
{cola}"""


# ---------------------------------------------------------------- infografía del mes
pm = [p for p in P if p["mes"] == MES]
c = cifras(pm)
top = ranking(MES)[:50]
n = len(top)
mitad = (n + 1) // 2
COLS = "44px minmax(0, 1fr) 84px 66px"


def fila_mes(i, r):
    bg = "rgba(252,238,10,0.07)" if i == 1 else "transparent"
    col = "#FCEE0A" if i <= 3 else "#6E6E80"
    return f"""
          <div style="display: grid; grid-template-columns: {COLS}; gap: 8px; align-items: center; padding: 5px 10px; border-bottom: 1px solid #23232E; background: {bg}">
            <div style="font-family: Oxanium, sans-serif; font-weight: 800; font-size: 20px; line-height: 1.25; color: {col}">{i}</div>
            <div style="min-width: 0; font-weight: 700; font-size: 20px; line-height: 1.25; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{esc(r['jugador'])}</div>
            <div style="text-align: right; font-size: 17px; font-variant-numeric: tabular-nums; color: #C4C4CE">{rec(r)}</div>
            <div style="text-align: right; font-family: Oxanium, sans-serif; font-weight: 700; font-size: 20px; font-variant-numeric: tabular-nums; color: #00E5F0">{r['rating']}</div>
          </div>
        """


def columna(filas):
    return f"""      <div style="display: flex; flex-direction: column; min-width: 0">
        <div style="display: grid; grid-template-columns: {COLS}; gap: 8px; padding: 0 10px 8px; font-size: 14px; font-weight: 600; letter-spacing: 1.5px; color: #8C8C9C; text-transform: uppercase; border-bottom: 2px solid #FCEE0A">
          <div>#</div><div>Jugador</div><div style="text-align: right">V-D-E</div><div style="text-align: right">Rating</div>
        </div>
        {''.join(filas)}
      </div>"""


camp = collections.Counter(p["jugador"] for p in pm if p["showdown"] and p["titulo"])
orden_c = sorted(camp.items(), key=lambda x: (-x[1], x[0].lower()))
varios = [(j, k) for j, k in orden_c if k > 1]
uno = [j for j, k in orden_c if k == 1]
if varios:
    grandes = "".join(f'\n      <div style="font-size: 26px; font-weight: 700">{esc(j)} <span style="color: #FCEE0A">×{k}</span></div>' for j, k in varios)
    resto = (f'\n    <div style="font-size: 17px; line-height: 1.45; color: #B4B4C2">I un cadascun: {esc(", ".join(uno[:-1]) + " i " + uno[-1] if len(uno) > 1 else uno[0])}.</div>' if uno else "")
else:  # todos con uno: van en grande
    grandes = "".join(f'\n      <div style="font-size: 26px; font-weight: 700">{esc(j)}</div>' for j in uno)
    resto = ""
if not camp:
    grandes = '\n      <div style="font-size: 22px; color: #B4B4C2">Encara no n\'hi ha.</div>'
showdowns = f"""  <div style="border: 1px solid #2A2A36; background: #14141C; padding: 18px 22px; display: flex; flex-direction: column; gap: 10px">
    <div style="font-family: Oxanium, sans-serif; font-weight: 700; font-size: 20px; letter-spacing: 3px; color: #FCEE0A">CAMPIONS DE SHOWDOWN</div>
    <div style="display: flex; flex-wrap: wrap; gap: 10px 28px; align-items: baseline">{grandes}
    </div>{resto}
  </div>"""

sub_mes = f"{nom(MES).upper()} {MES[:4]}" + (f" · {fins.upper()}" if parcial else "")
tit_top = (f"TOP {n}" if n == 50 else f"ELS {n} AMB POSICIÓ") + f" · MÍNIM {MIN} PARTIDES"
nota_mes = (f"Rating tipus Elo (1500 = jugador mitjà) només amb les partides de construït {de(MES)}"
            + (f" ({fins}; el mes encara no ha acabat)" if parcial else "")
            + f", en tornejos de botigues catalanes publicats a Melee.gg. Mínim {MIN} partides. Els byes i els empats intencionals no compten. Dades a {FDATOS}.")
cuerpo = cabecera("Rànquing de construït", sub_mes) + f"""
  <div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px">
{caja(c['t'], 'tornejos')}
{caja(c['j'], 'jugadors')}
{caja(c['s'], 'showdowns')}
{caja(c['b'], 'botigues')}
  </div>

  <div style="display: flex; flex-direction: column; gap: 10px">
    <div style="font-family: Oxanium, sans-serif; font-weight: 700; font-size: 22px; letter-spacing: 3px; color: #FCEE0A">{tit_top}</div>
    <div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px">
{columna([fila_mes(i + 1, r) for i, r in enumerate(top[:mitad])])}
{columna([fila_mes(i + 1 + mitad, r) for i, r in enumerate(top[mitad:])])}
    </div>
  </div>

{showdowns}

  <div style="margin-top: auto; font-size: 14px; line-height: 1.45; color: #8C8C9C">{nota_mes}</div>
</div>"""
head, cola = plantilla(os.path.join(REPO, "infografia.html"))
head = head.replace(head[head.find("<title>"):head.find("</title>") + 8], f"<title>Rànquing de construït · {nom(MES).capitalize()} {MES[:4]}</title>")
enl = '<a class="torna" href="./">← Busca la teva posició al rànquing</a><a class="torna" href="historic.html" style="padding-top:0">Històric: com anem →</a>'
open(os.path.join(REPO, "infografia.html"), "w", encoding="utf-8").write(pagina(head, cola, enl, cuerpo))

# ---------------------------------------------------------------- histórico
MESES = sorted({p["mes"] for p in P if p["mes"] >= "2026-09"})  # abril: 1 torneo de fecha dudosa, fuera de las barras
porm = {m: cifras([p for p in P if p["mes"] == m]) for m in MESES}
tot = cifras(P)
completos = [m for m in MESES if not (m == ULT[:7] and parcial_ult)]


def barras(titulo, k):
    mx = max(porm[m][k] for m in MESES) or 1
    filas = ""
    for m in MESES:
        v = porm[m][k]
        color = "#FCEE0A" if m == MESES[-1] else "#4A4A5C"
        et = abr(m) + ("*" if m == ULT[:7] and parcial_ult else "")
        filas += f"""
            <div style="display: grid; grid-template-columns: 44px minmax(0, 1fr) 52px; gap: 10px; align-items: center">
              <div style="font-size: 15px; color: #9A9AAA">{et}</div>
              <div style="height: 22px; background: #1C1C26"><div style="height: 22px; width: {round(100 * v / mx)}%; background: {color}"></div></div>
              <div style="text-align: right; font-family: Oxanium, sans-serif; font-weight: 700; font-size: 20px; font-variant-numeric: tabular-nums">{v}</div>
            </div>
          """
    return f"""
        <div style="display: flex; flex-direction: column; gap: 6px">
          <div style="font-weight: 700; font-size: 19px">{titulo}</div>
          {filas}
        </div>
      """


fx = lambda a, b: f"×{a / b:.1f}".replace(".", ",")
m0, m1 = completos[0], completos[-1]
creix = f"De {nom(m0)} a {nom(m1)}: <b style=\"color: #00E5F0\">{fx(porm[m1]['t'], porm[m0]['t'])}</b> tornejos i <b style=\"color: #00E5F0\">{fx(porm[m1]['j'], porm[m0]['j'])}</b> jugadors"
top15 = ranking("todos")[:15]
posm = {r["jugador"]: i + 1 for i, r in enumerate(ranking(ULT[:7]))}
C6 = "56px minmax(0, 1fr) 110px 96px 84px 120px"


def fila_h(i, r):
    bg = "rgba(252,238,10,0.07)" if i == 1 else "transparent"
    col = "#FCEE0A" if i <= 3 else "#6E6E80"
    pm_ = posm.get(r["jugador"])
    return f"""
      <div style="display: grid; grid-template-columns: {C6}; gap: 10px; align-items: center; padding: 5px 14px; border-bottom: 1px solid #23232E; background: {bg}">
        <div style="font-family: Oxanium, sans-serif; font-weight: 800; font-size: 24px; line-height: 1.25; color: {col}">{i}</div>
        <div style="font-weight: 700; font-size: 22px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{esc(r['jugador'])}</div>
        <div style="text-align: right; font-size: 18px; font-variant-numeric: tabular-nums; color: #C4C4CE">{rec(r)}</div>
        <div style="text-align: right; font-size: 18px; font-variant-numeric: tabular-nums; color: #C4C4CE">{r['torneos']}</div>
        <div style="text-align: right; font-size: 18px; font-variant-numeric: tabular-nums; color: #C4C4CE">{r['titulos']}</div>
        <div style="text-align: right; white-space: nowrap"><span style="font-family: Oxanium, sans-serif; font-weight: 700; font-size: 22px; color: #00E5F0">{r['rating']}</span><span style="font-size: 15px; color: #9A9AAA"> · {ordinal(pm_) if pm_ else '—'}</span></div>
      </div>
    """


todos = [r for r in R if r["amb"] == "todos"]


def record(etq, k):
    m = max(r[k] for r in todos)
    q = sorted((r["jugador"] for r in todos if r[k] == m), key=str.lower)
    nm = ", ".join(q)
    fs = "font-size: 20px" if len(q) == 1 else "font-size: 17px; line-height: 1.25"
    return f"""    <div style="border: 1px solid #2A2A36; background: #14141C; padding: 14px 16px; display: flex; flex-direction: column; gap: 4px">
      <div style="font-size: 14px; color: #9A9AAA">{etq}</div>
      <div style="font-weight: 700; {fs}">{esc(nm)}</div>
      <div style="font-family: Oxanium, sans-serif; font-weight: 700; font-size: 24px; color: #FCEE0A">{m}</div>
    </div>"""


ult_abr = abr(ULT[:7])
rango = f"{nom(MESES[0]).upper()}–{nom(MESES[-1]).upper()} {MESES[-1][:4]}" + (f" · {fins.upper()}" if parcial_ult else "")
nota_h = (f"Rating tipus Elo (1500 = jugador mitjà) amb totes les partides de construït des de l'inici; «{ult_abr}» és la posició al rànquing {de(ULT[:7])}"
          + (f" ({fins})" if parcial_ult else "") + " («—» si no hi arriba). Mínim 5 partides."
          + (f" *{nom(ULT[:7]).capitalize()} encara no ha acabat ({fins})." if parcial_ult else "")
          + f" Tornejos de botigues catalanes publicats a Melee.gg. Els totals inclouen un torneig de Singleton de l'abril amb data dubtosa. Dades a {FDATOS}.")
cuerpo = cabecera("Com anem", f"CONSTRUÏT · {rango}", gap=24) + f"""
  <div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px">
{caja(tot['t'], 'tornejos en total', '14px 18px', 44, 16)}
{caja(tot['j'], 'jugadors diferents', '14px 18px', 44, 16)}
{caja(tot['s'], 'showdowns', '14px 18px', 44, 16)}
{caja(tot['b'], 'botigues', '14px 18px', 44, 16)}
  </div>

  <div style="display: flex; flex-direction: column; gap: 12px">
    <div style="display: flex; justify-content: space-between; align-items: baseline; gap: 16px; flex-wrap: wrap">
      <div style="font-family: Oxanium, sans-serif; font-weight: 700; font-size: 22px; letter-spacing: 3px; color: #FCEE0A">L'ESCENA MES A MES</div>
      <div style="font-size: 18px; color: #D6D6DE">{creix}</div>
    </div>
    <div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px 36px">
      {barras('Tornejos', 't')}{barras('Jugadors', 'j')}{barras('Showdowns', 's')}{barras('Botigues', 'b')}
    </div>
  </div>

  <div style="display: flex; flex-direction: column">
    <div style="font-family: Oxanium, sans-serif; font-weight: 700; font-size: 22px; letter-spacing: 3px; color: #FCEE0A; margin-bottom: 10px">TOP 15 DE TOTS ELS MESOS</div>
    <div style="display: grid; grid-template-columns: {C6}; gap: 10px; padding: 0 14px 8px; font-size: 14px; font-weight: 600; letter-spacing: 1.5px; color: #8C8C9C; text-transform: uppercase; border-bottom: 2px solid #FCEE0A">
      <div>#</div><div>Jugador</div><div style="text-align: right">V-D-E</div><div style="text-align: right">Tornejos</div><div style="text-align: right">Títols</div><div style="text-align: right">Rating · {ult_abr}</div>
    </div>
    {''.join(fila_h(i + 1, r) for i, r in enumerate(top15))}
  </div>

  <div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px">
{record('Més tornejos', 'torneos')}
{record('Més victòries', 'v')}
{record('Més títols', 'titulos')}
{record('Més showdowns', 'showdowns_ganados')}
  </div>

  <div style="margin-top: auto; font-size: 14px; line-height: 1.45; color: #8C8C9C">{nota_h}</div>
</div>"""
head, cola = plantilla(os.path.join(REPO, "historic.html"))
enl = f'<a class="torna" href="./">← Busca la teva posició al rànquing</a><a class="torna" href="infografia.html" style="padding-top:0">Infografia {("d'" if nom(MES)[0] in "aeiou" else "de ") + nom(MES)} →</a>'
open(os.path.join(REPO, "historic.html"), "w", encoding="utf-8").write(pagina(head, cola, enl, cuerpo))
print("Mes:", MES, c, "· top", n, "· campeones:", orden_c)
print("Histórico:", tot, porm, creix)
print("Top 15:", [(r["jugador"], r["rating"], posm.get(r["jugador"])) for r in top15])
