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

```bash
python -m ia_juego
```

Se abre un menú para elegir el juego.

### Paso 1: Tres en raya contra la IA

Elige el nivel:
- `facil`: la IA juega al azar.
- `dificil`: la IA usa **minimax**, prueba todas las partidas posibles y nunca pierde.

El código está en `ia_juego/tres_en_raya.py`, comentado para aprender cómo funciona.

### Paso 2: Adivinanzas que aprenden

Piensa en un animal y la IA intenta adivinarlo con preguntas de sí o no.
Si falla, le enseñas el animal y una pregunta nueva, y lo recuerda para la
próxima vez (se guarda en `memoria_adivinanzas.json`).

El código está en `ia_juego/adivinanzas.py`: la IA guarda lo que sabe en un
**árbol de decisiones**.
