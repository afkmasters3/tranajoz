from ia_juego.adivinanzas import arbol_inicial, cargar, contar_animales, guardar, jugar


def respuestas(*textos):
    """Simula lo que escribe el jugador, en orden."""
    it = iter(textos)
    return lambda _pregunta="": next(it)


def test_adivina_animal_conocido():
    arbol = arbol_inicial()
    # ¿Vive en el agua? n, ¿Puede volar? n, ¿Mascota? s, ¿Es un perro? s
    assert jugar(arbol, respuestas("n", "n", "s", "s")) is True


def test_aprende_animal_nuevo():
    arbol = arbol_inicial()
    antes = contar_animales(arbol)
    entrada = respuestas("n", "n", "s", "n",         # llega a "un perro" y falla
                         "un gato", "Maúlla", "s")    # le enseñamos
    assert jugar(arbol, entrada) is False
    assert contar_animales(arbol) == antes + 1

    # La próxima vez lo adivina: ... ¿Mascota? s, ¿Maúlla? s, ¿Es un gato? s
    assert jugar(arbol, respuestas("n", "n", "s", "s", "s")) is True
    # Y sigue sabiendo el perro: ... ¿Maúlla? n, ¿Es un perro? s
    assert jugar(arbol, respuestas("n", "n", "s", "n", "s")) is True


def test_pregunta_se_normaliza():
    arbol = {"respuesta": "un perro"}
    jugar(arbol, respuestas("n", "un pez", "vive en el agua", "s"))
    assert arbol["pregunta"] == "¿vive en el agua?"
    assert arbol["si"] == {"respuesta": "un pez"}
    assert arbol["no"] == {"respuesta": "un perro"}


def test_respuesta_invalida_se_repite():
    arbol = {"respuesta": "un perro"}
    assert jugar(arbol, respuestas("quizás", "s")) is True


def test_guardar_y_cargar(tmp_path):
    ruta = tmp_path / "memoria.json"
    assert cargar(ruta) == arbol_inicial()      # sin archivo: árbol inicial
    arbol = {"respuesta": "un ñandú"}
    guardar(arbol, ruta)
    assert cargar(ruta) == arbol


def test_ensenar_directo():
    from ia_juego.adivinanzas import ensenar
    hoja = {"respuesta": "un perro"}
    ensenar(hoja, "un loro", "Habla", True)
    assert hoja == {"pregunta": "¿Habla?", "si": {"respuesta": "un loro"},
                    "no": {"respuesta": "un perro"}}
