"""Actualització setmanal de la web del rànquing.

Ús:  python3 -I scripts/actualitzar.py DIR_ESCENA
DIR_ESCENA = carpeta amb fuente/construir.py i datos/ de l'artifact «Escena Cyberpunk Catalunya» (ja actualitzats).
Fa: ranking.py → datos.json (mes de la infografia + mes anterior + tots) → infografia.html i historic.html.
Mes de la infografia: el de l'últim torneig, si ja porta 7 dies o més; si no, el mes anterior.
Escriu un resum a resum.txt (fora del repo, a la carpeta de treball).
"""
import datetime as dt
import json
import os
import subprocess
import sys

ESC = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.dirname(REPO), "out_ranking")
py = lambda *a: subprocess.run([sys.executable, "-I", *a], check=True, capture_output=True, text=True).stdout

log = py(os.path.join(REPO, "scripts", "ranking.py"), ESC, OUT)
assert "Diferencia máxima con construir.py (construido, todas): 0" in log, log
res = json.load(open(os.path.join(OUT, "resumen.json"), encoding="utf-8"))["rows"][0]
ult = res["ultimo_torneo"]
meses = [p["id"] for p in json.loads(res["periodos"]) if p["id"] != "todos"]
meses.sort()
m_ult = ult[:7]
# Mes de la infografia: el de l'últim torneig si ja porta 7 dies; si no, l'anterior (que sí que és sencer).
mes = m_ult if int(ult[8:]) >= 7 or len(meses) < 2 else meses[meses.index(m_ult) - 1]
abans = [m for m in meses if m < mes][-1:]
per = ([mes] if mes == m_ult else [mes, m_ult]) + abans  # el primer és el que surt per defecte
hoy = dt.date.today().strftime("%d/%m/%Y")
a = py(os.path.join(REPO, "scripts", "datos_web.py"), OUT, os.path.join(REPO, "datos.json"), *per)
b = py(os.path.join(REPO, "scripts", "infografias.py"), OUT, REPO, mes, hoy)
resum = f"Últim torneig: {ult} · periodes web: {per} · infografia: {mes}\n{a}\n{b}"
open(os.path.join(os.path.dirname(REPO), "resum.txt"), "w", encoding="utf-8").write(resum)
print(resum)
