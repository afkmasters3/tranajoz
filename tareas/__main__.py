"""Interfaz de línea de comandos.

Uso:
    python -m tareas agregar "Comprar pan"
    python -m tareas listar [--pendientes]
    python -m tareas completar 1
    python -m tareas eliminar 1
"""
import argparse
import sys

from .gestor import GestorTareas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tareas", description="Gestor de tareas")
    parser.add_argument("--archivo", default="tareas.json", help="archivo JSON de datos")
    sub = parser.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("agregar", help="añade una tarea")
    p.add_argument("titulo")
    p = sub.add_parser("listar", help="muestra las tareas")
    p.add_argument("--pendientes", action="store_true")
    for nombre in ("completar", "eliminar"):
        p = sub.add_parser(nombre, help=f"{nombre} una tarea por id")
        p.add_argument("id", type=int)

    args = parser.parse_args(argv)
    gestor = GestorTareas(args.archivo)

    try:
        if args.comando == "agregar":
            t = gestor.agregar(args.titulo)
            print(f"Añadida #{t.id}: {t.titulo}")
        elif args.comando == "listar":
            tareas = gestor.listar(args.pendientes)
            if not tareas:
                print("No hay tareas.")
            for t in tareas:
                marca = "x" if t.completada else " "
                print(f"[{marca}] #{t.id} {t.titulo}")
        elif args.comando == "completar":
            t = gestor.completar(args.id)
            print(f"Completada #{t.id}: {t.titulo}")
        elif args.comando == "eliminar":
            gestor.eliminar(args.id)
            print(f"Eliminada #{args.id}")
    except (KeyError, ValueError) as e:
        print(f"Error: {e.args[0]}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
