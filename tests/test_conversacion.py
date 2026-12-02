from ia_juego.conversacion import Chatbot, calcular, normalizar


def bot(tmp_path):
    return Chatbot(tmp_path / "memoria.json")


def test_normalizar_quita_tildes_y_signos():
    assert normalizar("¿Cómo ESTÁS?") == "como estas"


def test_recuerda_nombre_entre_sesiones(tmp_path):
    b = bot(tmp_path)
    respuesta, _ = b.responder("Hola, me llamo Angel")
    assert "Angel" in respuesta
    otro = bot(tmp_path)              # como si abrieras el programa de nuevo
    assert otro.nombre == "Angel"
    assert "Angel" in otro.saludo()
    assert "Angel" in otro.responder("¿cómo me llamo?")[0]


def test_aprende_respuestas_nuevas(tmp_path):
    b = bot(tmp_path)
    respuesta, accion = b.responder("¿Cuál es tu comida favorita?")
    assert accion == "no_entendi"
    b.aprender("¿Cuál es tu comida favorita?", "¡Los bits con kétchup!")
    assert bot(tmp_path).responder("cual es tu comida favorita") == ("¡Los bits con kétchup!", None)


def test_acciones_de_juegos_y_salida(tmp_path):
    b = bot(tmp_path)
    assert b.responder("juguemos tres en raya")[1] == "tres_en_raya"
    assert b.responder("hazme una adivinanza")[1] == "adivinanzas"
    assert b.responder("chao")[1] == "salir"


def test_cuentas():
    assert calcular("cuánto es 7 x 8") == "Eso da 56."
    assert calcular("10 entre 4") == "Eso da 2.5."
    assert calcular("3 más 2") == "Eso da 5."
    assert "cero" in calcular("5 / 0")
    assert calcular("hola") is None


def test_conversacion_completa(tmp_path):
    from ia_juego.conversacion import main
    textos = iter(["me llamo Ana", "como estas", "que es un agujero negro",
                   "Algo que se traga la luz", "que es un agujero negro", "chao"])
    main(tmp_path / "memoria.json", entrada=lambda _="": next(textos))
    assert bot(tmp_path).responder("Qué es un agujero negro?")[0] == "Algo que se traga la luz"


def test_estado_de_animo(tmp_path):
    b = bot(tmp_path)
    assert "lo siento" in b.responder("no estoy bien")[0]
    assert "Qué bueno" in b.responder("estoy bien")[0]
    assert b.responder("tengo un gato")[1] != "tres_en_raya"
    assert b.responder("juguemos al gato")[1] == "tres_en_raya"
