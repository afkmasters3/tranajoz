"""Tres en raya contra la IA.

El tablero es una lista de 9 casillas, numeradas así:

     1 | 2 | 3
    ---+---+---
     4 | 5 | 6
    ---+---+---
     7 | 8 | 9

Cada casilla tiene "X", "O" o " " (vacía). Por dentro usamos los
índices 0 a 8; al jugador le mostramos los números 1 a 9.

Hay dos niveles de IA:
- "facil":   elige una casilla vacía al azar.
- "dificil": usa minimax, que prueba TODAS las partidas posibles
             y elige la jugada que mejor le resulta. Nunca pierde.
"""
import random

VACIA = " "

# Las 8 líneas que ganan: 3 filas, 3 columnas y 2 diagonales.
LINEAS = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
]


def tablero_nuevo() -> list[str]:
    return [VACIA] * 9


def casillas_libres(tablero: list[str]) -> list[int]:
    return [i for i, c in enumerate(tablero) if c == VACIA]


def ganador(tablero: list[str]) -> str | None:
    """Devuelve "X" u "O" si alguien ganó, "empate" si no quedan casillas, o None."""
    for a, b, c in LINEAS:
        if tablero[a] != VACIA and tablero[a] == tablero[b] == tablero[c]:
            return tablero[a]
    if not casillas_libres(tablero):
        return "empate"
    return None


def rival(ficha: str) -> str:
    return "O" if ficha == "X" else "X"


# ---------------------------------------------------------------- IA fácil

def jugada_facil(tablero: list[str], ficha: str) -> int:
    return random.choice(casillas_libres(tablero))


# -------------------------------------------------------------- IA difícil

def minimax(tablero: list[str], turno: str, yo: str) -> int:
    """Puntúa el tablero desde el punto de vista de `yo`.

    +10 si gano, -10 si pierdo, 0 si empato. Restamos la profundidad
    (casillas ya ocupadas) para que prefiera ganar rápido y perder tarde.

    La idea: en mi turno elijo la jugada con MÁS puntos; en el turno del
    rival supongo que él elige la que me deja con MENOS puntos.
    """
    resultado = ganador(tablero)
    ocupadas = 9 - len(casillas_libres(tablero))
    if resultado == yo:
        return 10 - ocupadas
    if resultado == rival(yo):
        return ocupadas - 10
    if resultado == "empate":
        return 0

    puntos = []
    for i in casillas_libres(tablero):
        tablero[i] = turno                 # pruebo la jugada...
        puntos.append(minimax(tablero, rival(turno), yo))
        tablero[i] = VACIA                 # ...y la deshago
    return max(puntos) if turno == yo else min(puntos)


def jugada_dificil(tablero: list[str], ficha: str) -> int:
    mejores, mejor_puntaje = [], None
    for i in casillas_libres(tablero):
        tablero[i] = ficha
        puntaje = minimax(tablero, rival(ficha), ficha)
        tablero[i] = VACIA
        if mejor_puntaje is None or puntaje > mejor_puntaje:
            mejores, mejor_puntaje = [i], puntaje
        elif puntaje == mejor_puntaje:
            mejores.append(i)
    # Si varias jugadas son igual de buenas, elige una al azar para variar.
    return random.choice(mejores)


NIVELES = {"facil": jugada_facil, "dificil": jugada_dificil}


# ------------------------------------------------------------ Terminal

def dibujar(tablero: list[str]) -> str:
    celdas = [c if c != VACIA else str(i + 1) for i, c in enumerate(tablero)]
    filas = [" " + " | ".join(celdas[f * 3:f * 3 + 3]) for f in range(3)]
    return "\n---+---+---\n".join(filas)


def pedir_jugada(tablero: list[str], entrada=input) -> int:
    while True:
        texto = entrada("Tu jugada (1-9): ").strip()
        if texto.isdigit() and 1 <= int(texto) <= 9 and tablero[int(texto) - 1] == VACIA:
            return int(texto) - 1
        print("Esa casilla no vale. Elige un número libre del 1 al 9.")


def jugar(nivel: str = "dificil", empieza_humano: bool = True, entrada=input) -> str:
    """Juega una partida en la terminal. Devuelve "X", "O" o "empate"."""
    tablero = tablero_nuevo()
    humano, ia = "X", "O"
    pensar = NIVELES[nivel]
    turno = humano if empieza_humano else ia

    while ganador(tablero) is None:
        print("\n" + dibujar(tablero) + "\n")
        if turno == humano:
            tablero[pedir_jugada(tablero, entrada)] = humano
        else:
            casilla = pensar(tablero, ia)
            tablero[casilla] = ia
            print(f"La IA juega en la casilla {casilla + 1}.")
        turno = rival(turno)

    print("\n" + dibujar(tablero) + "\n")
    resultado = ganador(tablero)
    if resultado == humano:
        print("¡Ganaste! 🎉")
    elif resultado == ia:
        print("Gané yo. 🤖 ¿Otra?")
    else:
        print("Empate. Buen partido.")
    return resultado


def main() -> None:
    print("=== Tres en raya contra la IA ===")
    nivel = ""
    while nivel not in NIVELES:
        nivel = input("Nivel (facil / dificil): ").strip().lower()
    while True:
        jugar(nivel)
        if input("\n¿Jugar otra vez? (s/n): ").strip().lower() != "s":
            print("¡Hasta la próxima!")
            break


if __name__ == "__main__":
    main()
