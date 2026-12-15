"""datos.json de la web pública (ingseyl.github.io/ranking-cyberpunk-cat) desde la salida de ranking.py.

Uso:  python3 -I datos_web.py DIR_SALIDA_RANKING DESTINO.json MES [MES ...]
Periodos de la web: los MES indicados (el primero sale por defecto) + «Tots els mesos».
"""
import json
import os
import sys

OUT, DEST, MESES = sys.argv[1], sys.argv[2], sys.argv[3:]
MIN = 5
R = json.load(open(os.path.join(OUT, "ranking.json"), encoding="utf-8"))["rows"]
P = json.load(open(os.path.join(OUT, "participaciones.json"), encoding="utf-8"))["rows"]
RES = json.load(open(os.path.join(OUT, "resumen.json"), encoding="utf-8"))["rows"][0]
MES_CA = ["gener", "febrer", "març", "abril", "maig", "juny", "juliol", "agost", "setembre", "octubre", "novembre", "desembre"]
nom = lambda m: MES_CA[int(m[5:]) - 1]
art = lambda m: ("l’" if nom(m)[0] in "aeiou" else "el ") + nom(m)  # «l’octubre», «el novembre»
de_art = lambda m: ("de l’" if nom(m)[0] in "aeiou" else "del ") + nom(m)


def orden(rows, key_r, key_n):
    ok = sorted([r for r in rows if r[key_n] >= MIN and r[key_r] is not None], key=lambda r: (-r[key_r], -r[key_n], r["jugador"].lower()))
    return {r["jugador"]: i + 1 for i, r in enumerate(ok)}


por_amb = {}
for r in R:
    por_amb.setdefault(r["amb"], []).append(r)

jug = {}
for amb in MESES + ["todos"]:
    rows = por_amb[amb]
    pos = orden(rows, "rating", "partidos")
    if amb == "todos":
        prev = orden([r for r in rows if r["rating_prev"] is not None], "rating_prev", "partidos_prev")
        mref = RES["mes_actual"]
        ref = f"Abans {de_art(mref)} {mref[:4]}"
    else:
        ra = rows[0]["ref_amb"]
        prev = orden(por_amb.get(ra, []), "rating", "partidos") if ra else {}
        ref = ((f"A l’{nom(ra)}" if nom(ra)[0] in "aeiou" else f"Al {nom(ra)}") + f" {ra[:4]}") if ra else "No consta"
    rows = sorted(rows, key=lambda r: (pos.get(r["jugador"]) is None, pos.get(r["jugador"], 0), -r["rating"]))
    j = []
    for r in rows:
        p = r["jugador"]
        pp = prev.get(p)
        j.append([p, pos.get(p), r["rating"], r["v"], r["d"], r["e"], r["torneos"], r["titulos"], r["top4"],
                  r["showdowns_ganados"], r["showdowns"], r["tienda"], r["ciudad"],
                  pp, r["rating_prev"] if pp else None, r["partidos_prev"]])
    jug[amb] = {"total": len(pos), "j": j, "ref": ref, "total_prev": len(prev)}

# Torneos añadidos a mano (id no numérico): sin enlace a Melee y con nombre en catalán para la web.
nom_t = lambda x: x["torneo"] if str(x["id"]).isdigit() else f"Torneig de {x['tienda']} (afegit a mà, no és a Melee)"
tor = [[x["jugador"], x["fecha"], nom_t(x), x["tienda"], x["puesto"], x["jugadores"], x["record"], x["titulo"], x["showdown"], x["id"]]
       for x in P]
per = [{"id": m, "nombre": f"{nom(m).capitalize()} {m[:4]}"} for m in MESES] + [{"id": "todos", "nombre": "Tots els mesos"}]
d = {"periodos": per, "min": MIN, "datos": RES["recogida"], "ultimo": RES["ultimo_torneo"], "jug": jug, "tor": tor}
json.dump(d, open(DEST, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
for amb, v in jug.items():
    print(amb, "posicions:", v["total"], "· files:", len(v["j"]), "· ref:", v["ref"], v["total_prev"], "· top3:", [r[:3] for r in v["j"][:3]])
print("tornejos (participacions):", len(tor), "·", os.path.getsize(DEST) // 1024, "KB")
