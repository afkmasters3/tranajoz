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
