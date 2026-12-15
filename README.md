# Rànquing Cyberpunk TCG · Catalunya

Pàgina de consulta del rànquing de construït de Cyberpunk TCG a Catalunya.

- `index.html`: la pàgina (cerca per nick de Melee.gg).
- `datos.json`: les dades, generades a partir dels tornejos de botigues catalanes publicats a Melee.gg.

Rating tipus Elo (1500 = jugador mitjà), calculat amb totes les partides de construït del període alhora. Mínim 5 partides per tenir posició.

## Actualització

Cada dilluns, una tasca programada llegeix les dades de l'escena (tornejos de Melee.gg), executa `scripts/actualitzar.py` i publica `datos.json`, `infografia.html` i `historic.html`.
