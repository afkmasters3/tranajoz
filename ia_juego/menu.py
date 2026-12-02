"""Menú principal: elige con qué jugar."""
from . import adivinanzas, conversacion, tres_en_raya

JUEGOS = {
    "1": ("Tres en raya", tres_en_raya.main),
    "2": ("Adivinanzas", adivinanzas.main),
    "3": ("Conversar", conversacion.main),
}


def main() -> None:
    print("🤖 ¡Hola! Soy tu IA. ¿A qué jugamos?")
    while True:
        print()
        for tecla, (nombre, _) in JUEGOS.items():
            print(f"  {tecla}. {nombre}")
        print("  0. Salir")
        opcion = input("Elige una opción: ").strip()
        if opcion == "0":
            print("¡Hasta pronto! 👋")
            break
        if opcion in JUEGOS:
            print()
            JUEGOS[opcion][1]()
        else:
            print("Esa opción no existe.")


if __name__ == "__main__":
    main()
