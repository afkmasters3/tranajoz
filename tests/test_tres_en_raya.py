from ia_juego.tres_en_raya import (
    VACIA, ganador, jugada_dificil, jugada_facil, casillas_libres, tablero_nuevo,
)


def tablero(texto: str) -> list[str]:
    return [VACIA if c == "." else c for c in texto]


def test_ganador_filas_columnas_diagonales():
    assert ganador(tablero("XXX......")) == "X"
    assert ganador(tablero("O..O..O..")) == "O"
    assert ganador(tablero("X...X...X")) == "X"
    assert ganador(tablero(".........")) is None
    assert ganador(tablero("XOXXOOOXX")) == "empate"


def test_facil_elige_casilla_libre():
    t = tablero("XOXOXO...")
    for _ in range(20):
        assert jugada_facil(t, "X") in (6, 7, 8)


def test_dificil_gana_si_puede():
    # O tiene 4 y 5: debe jugar 3 para ganar.
    assert jugada_dificil(tablero("XX..OO..X"), "O") == 3


def test_dificil_bloquea():
    # X amenaza con 0,1 -> O debe tapar 2.
    assert jugada_dificil(tablero("XX..O...."), "O") == 2


def test_dificil_nunca_pierde():
    """Recorre TODAS las respuestas posibles del humano: la IA nunca pierde."""
    def explorar(t, turno):
        r = ganador(t)
        if r is not None:
            assert r != "X", f"La IA perdió: {t}"
            return
        if turno == "O":
            t[jugada_dificil(t, "O")] = "O"
            explorar(t, "X")
        else:
            for i in casillas_libres(t):
                copia = t.copy()
                copia[i] = "X"
                explorar(copia, "O")

    explorar(tablero_nuevo(), "X")   # empieza el humano
    explorar(tablero_nuevo(), "O")   # empieza la IA
