# tranajoz

Código de ejemplo: un gestor de tareas por línea de comandos en Python (sin dependencias).

## Uso

```bash
python -m tareas agregar "Comprar pan"
python -m tareas listar
python -m tareas completar 1
python -m tareas listar --pendientes
python -m tareas eliminar 1
```

Las tareas se guardan en `tareas.json` (cámbialo con `--archivo`).

## Pruebas

```bash
pip install pytest
python -m pytest
```

## IA interactiva (proyecto de juego)

Una IA con la que se puede jugar y conversar, construida paso a paso.

### Paso 1: Tres en raya contra la IA

```bash
python -m ia_juego
```

Elige el nivel:
- `facil`: la IA juega al azar.
- `dificil`: la IA usa **minimax**, prueba todas las partidas posibles y nunca pierde.

El código está en `ia_juego/tres_en_raya.py`, comentado para aprender cómo funciona.
