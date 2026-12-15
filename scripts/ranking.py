"""Ranking de jugadores de Catalunya (V2) · datos del dashboard «Ranking Cyberpunk Catalunya».

Uso:  python3 -I ranking.py DIR_ESCENA DIR_SALIDA

DIR_ESCENA = carpeta de la Escena Cyberpunk Catalunya con fuente/construir.py y datos/.
Ejecuta construir.py (mismas reglas: rating Bradley-Terry, byes e ID fuera, temporadas, formato)
y añade lo que el ranking necesita y la Escena no da. Solo construido, por mes (y «todos los meses»):
- rating de cada mes con solo los partidos de ese mes (mismo Bradley-Terry de la Escena);
- evolución semanal del rating dentro del periodo (cortes cada domingo, con todos los partidos hasta ese día);
- rating y partidos del mes anterior para el cambio de puesto (en «todos», lo jugado antes del último mes);
- tienda habitual, ciudad y provincia (por código postal), actividad en 30 días, showdowns;
- último mazo publicado en Melee, ficha del Sim y cruce con «yo».

Escribe en DIR_SALIDA: ranking.json, evolucion.json, participaciones.json, resumen.json.
"""
import collections
import datetime as dt
import json
import math
import os
import re
import runpy
import sys

import numpy as np

ESC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
sys.argv = ["construir.py", os.path.join(ESC, "datos")]
NS = runpy.run_path(os.path.join(ESC, "fuente", "construir.py"), run_name="escena")
PT, T, JUG, TEMPORADAS, YO = NS["PT"], NS["T"], NS["JUG"], NS["TEMPORADAS"], NS["YO"]
tiendas = NS["tiendas"]
ELO = NS["ELO"]

PROV = {"08": "Barcelona", "17": "Girona", "25": "Lleida", "43": "Tarragona"}
ORG = {}
for v in tiendas["cat"].values():
    ORG[v["name"]] = {"city": (v.get("city") or "").strip().title(), "prov": PROV.get((v.get("cp") or "")[:2], "no consta")}
SHOW_RX = re.compile(r"showdown", re.I)
# Torneos que Melee etiqueta «Night City Showdown» sin decirlo en el nombre (revisado con las etiquetas de Melee, 01/12/2026).
SHOW_IDS = {"508609"}  # 17.11.2026 · INGENIO BCN GAMES


class _Show:
    def search(self, nombre, tid=None):
        return bool(SHOW_RX.search(nombre or "")) or tid in SHOW_IDS


SHOW = _Show()
TOR = {t["id"]: t for t in T}


def rating_np(pares, prior=1.0, iters=4000, lr=0.05):
    """Mismo cálculo que rating() de construir.py (gradiente MAP Bradley-Terry), vectorizado."""
    if not pares:
        return {}
    jug = sorted({x for w, l, _ in pares for x in (w, l)})
    ix = {p: i for i, p in enumerate(jug)}
    W = np.array([ix[w] for w, _, _ in pares]); L = np.array([ix[l] for _, l, _ in pares])
    S = np.array([0.5 if d else 1.0 for _, _, d in pares])
    r = np.zeros(len(jug))
    for _ in range(iters):
        e = 1 / (1 + np.exp(r[L] - r[W]))
        d = S - e
        g = -prior * r + np.bincount(W, d, len(jug)) - np.bincount(L, d, len(jug))
        r += lr * g
    return {p: r[i] for i, p in enumerate(jug)}


def pares_de(pts, fmt):
    out = []
    for t in pts:
        if fmt == "c" and t["lim"]:
            continue
        if fmt == "s" and not t["lim"]:
            continue
        out += t["pares"]
    return out


def partidos_de(pts, fmt):
    n = collections.Counter()
    for w, l, _ in pares_de(pts, fmt):
        n[w] += 1; n[l] += 1
    return n


# Solo construido (decisión del usuario, 01/12/2026): fuera limitado y pachangas.
PC = [t for t in PT if not t["lim"]]
ULT = max(t["date"] for t in PC)
HOY = dt.date.today()
MESES = sorted({t["date"][:7] for t in PC})
MES_REF = MESES[-1]  # último mes con torneos: en «todos», Δ compara con el estado antes de este mes
NOMBRE_MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
nombre_mes = lambda m: f"{NOMBRE_MES[int(m[5:]) - 1]} {m[:4]}"


def mes_anterior(m):
    y, mm = int(m[:4]), int(m[5:])
    return f"{y - 1}-12" if mm == 1 else f"{y}-{mm - 1:02d}"


def domingos(ini, fin):
    d = dt.date.fromisoformat(ini)
    d += dt.timedelta(days=(6 - d.weekday()) % 7)
    out = []
    while d.isoformat() <= fin:
        out.append(d.isoformat()); d += dt.timedelta(days=7)
    if not out or out[-1] < fin:
        out.append(fin)
    return out


AMB = [("todos", "Todos los meses", None)] + [(m, nombre_mes(m), m) for m in MESES]
FMT = {"c": "Construido"}
JUGM = {}


def jug_de(amb):
    if amb not in JUGM:
        pts = PC if amb == "todos" else [t for t in PC if t["date"][:7] == amb]
        JUGM[amb] = {j["p"]: j for j in NS["agregar"](pts)} if pts else {}
    return JUGM[amb]


# Comprobación: el rating vectorizado reproduce el de la Escena (construido, todas las temporadas).
chk = rating_np(pares_de(PT, "c"))
ref = {j["p"]: j["rc"] for j in JUG["todas"] if j["rc"] is not None}
dif = max(abs(round(1500 + ELO * chk[p]) - ref[p]) for p in ref)
print("Diferencia máxima con construir.py (construido, todas):", dif)

ranking, evol = [], []
d30 = (HOY - dt.timedelta(days=30)).isoformat()
for amb, _, mes in AMB:
    pts_amb = PC if mes is None else [t for t in PC if t["date"][:7] == mes]
    jug_amb = jug_de(amb)
    # Referencia para Δ: el mes anterior (en «todos», todo lo jugado antes del último mes con torneos).
    if mes is None:
        prev_pts = [t for t in PC if t["date"][:7] < MES_REF]
        rp = {p: round(1500 + ELO * v) for p, v in rating_np(pares_de(prev_pts, "c")).items()}
        np_prev = partidos_de(prev_pts, "c")
        ref_txt = f"todo lo jugado antes de {nombre_mes(MES_REF)}"
        ref_amb = None
    else:
        ma = mes_anterior(mes)
        jp = jug_de(ma) if ma in MESES else {}
        rp = {p: j["rc"] for p, j in jp.items() if j["rc"] is not None}
        np_prev = {p: sum(j["c"]) for p, j in jp.items()}
        ref_txt = nombre_mes(ma)
        ref_amb = ma if ma in MESES else None  # la página compara con el ranking completo de ese mes
    # Evolución semanal dentro del periodo
    ini, fin = min(t["date"] for t in pts_amb), max(t["date"] for t in pts_amb)
    for c in domingos(ini, fin):
        sub = [t for t in pts_amb if t["date"] <= c]
        rr = rating_np(pares_de(sub, "c")); nn = partidos_de(sub, "c")
        for p, v in rr.items():
            evol.append({"amb": amb, "fmt": "c", "fecha": c, "jugador": p, "rating": round(1500 + ELO * v), "partidos": nn[p]})
    for p, j in jug_amb.items():
        rec = j["c"]
        if j["rc"] is None or sum(rec) == 0:
            continue
        evs = [e for e in j["ev"] if not e["lim"]]
        orgs = collections.Counter(e["org"] for e in evs)
        org = orgs.most_common(1)[0][0] if orgs else None
        lista = next((e["lista"] for e in reversed(evs) if e.get("lista")), None)
        sh = [e for e in evs if SHOW.search(e["t"], e["id"])]
        ranking.append({
            "amb": amb, "fmt": "c", "jugador": p, "ref": ref_txt, "ref_amb": ref_amb,
            "rating": j["rc"], "p_medio": j["pc"],
            "v": rec[0], "d": rec[1], "e": rec[2], "partidos": sum(rec),
            "tasa_aj": NS["adj"](rec),
            "torneos": len(evs), "titulos": sum(1 for e in evs if e["first"]),
            "top4": sum(1 for e in evs if e["puesto"] and e["puesto"] <= 4),
            "showdowns": len(sh), "showdowns_ganados": sum(1 for e in sh if e["first"]),
            "torneos_30d": sum(1 for e in evs if e["date"] >= d30), "ultimo": evs[-1]["date"] if evs else None,
            "tiendas": len(orgs), "tienda": org, "ciudad": ORG.get(org, {}).get("city") if org else None,
            "provincia": ORG.get(org, {}).get("prov", "no consta") if org else "no consta",
            "rating_prev": rp.get(p), "partidos_prev": np_prev.get(p, 0),
            "mazo": " / ".join(lista["ley"]) if lista else None,
            "sim": (j["sim"] or {}).get("nick"), "sim_rel": (j["sim"] or {}).get("rel"),
            "sim_pos": (j["sim"] or {}).get("pos"), "sim_div": (j["sim"] or {}).get("div"),
            "vs_yo": j["h2hc"], "yo": p == YO,
        })
    print(amb, "listo", len(jug_amb), "jugadores")

part = []
for j in JUG["todas"]:
    for e in j["ev"]:
        if e["lim"]:
            continue
        part.append({"jugador": j["p"], "fecha": e["date"], "mes": e["date"][:7], "torneo": e["t"], "id": e["id"], "tienda": e["org"],
                     "formato": "Construido", "temporada": e["temp"],
                     "puesto": e["puesto"], "jugadores": e["n"], "record": e["rec"], "titulo": e["first"],
                     "showdown": SHOW.search(e["t"], e["id"]),
                     "mazo": " / ".join(e["lista"]["ley"]) if e.get("lista") else None,
                     "url": f"https://melee.gg/Tournament/View/{e['id']}"})

rec = NS["recogida"]
resumen = [{"generado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "recogida": rec.get("fin") or rec.get("inicio"), "ultimo_torneo": ULT, "mes_actual": MES_REF,
            "torneos": len(PC), "jugadores": len(jug_de("todos")), "tiendas": len(tiendas["cat"]), "yo": YO,
            "periodos": json.dumps([{"id": a, "nombre": n} for a, n, _ in AMB], ensure_ascii=False)}]

CODE = open(os.path.abspath(__file__), encoding="utf-8").read()
CONS = open(os.path.join(ESC, "fuente", "construir.py"), encoding="utf-8").read()
meta = [{"label": "ranking.py", "value": CODE, "type": "code", "lang": "python"},
        {"label": "construir.py (Escena)", "value": CONS, "type": "code", "lang": "python"},
        {"label": "Entrada", "value": "Melee.gg (torneos de tiendas con CP 08/17/25/43) y ranking Ranked del Sim, leídos por recoger.py de la Escena"}]
for name, rows in [("ranking", ranking), ("evolucion", evol), ("participaciones", part), ("resumen", resumen)]:
    json.dump({"rows": rows, "meta": meta if name != "evolucion" else meta[:1]}, open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
    print(name, len(rows), os.path.getsize(os.path.join(OUT, name + ".json")) // 1024, "KB")
print("Meses:", MESES, "· último torneo:", ULT)
