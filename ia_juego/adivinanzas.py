"""Adivinanzas que aprenden.

Tú piensas en un animal y la IA intenta adivinarlo con preguntas de sí o no.
Si falla, le enseñas: le dices qué animal era y una pregunta nueva que lo
distinga. Lo guarda en un archivo, así que la próxima vez sabe más.

Cómo guarda lo que sabe: un "árbol de decisiones". Cada nodo es:
- una PREGUNTA con dos ramas: {"pregunta": "...", "si": nodo, "no": nodo}
- o una RESPUESTA (una hoja):  {"respuesta": "un perro"}

Para adivinar, empieza arriba y baja por "si" o "no" según lo que contestes,
hasta llegar a una hoja. Para aprender, cambia esa hoja por una pregunta nueva.
"""
import json
from pathlib import Path

# El archivo de memoria queda en la carpeta del proyecto (junto a ia_juego/).
ARCHIVO_MEMORIA = Path(__file__).resolve().parent.parent / "memoria_adivinanzas.json"


def arbol_inicial() -> dict:
    """Lo poco que sabe la IA antes de jugar contigo."""
    return {
        "pregunta": "¿Vive en el agua?",
        "si": {
            "pregunta": "¿Es un mamífero?",
            "si": {"respuesta": "un delfín"},
            "no": {"respuesta": "un tiburón"},
        },
        "no": {
            "pregunta": "¿Puede volar?",
            "si": {"respuesta": "un águila"},
            "no": {
                "pregunta": "¿Es una mascota común en las casas?",
                "si": {"respuesta": "un perro"},
                "no": {"respuesta": "un león"},
            },
        },
    }


def cargar(ruta: Path = ARCHIVO_MEMORIA) -> dict:
    """Lee la memoria del archivo; si no existe, empieza con el árbol inicial."""
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return arbol_inicial()


def guardar(arbol: dict, ruta: Path = ARCHIVO_MEMORIA) -> None:
    Path(ruta).write_text(json.dumps(arbol, ensure_ascii=False, indent=2), encoding="utf-8")


def contar_animales(nodo: dict) -> int:
    """Cuántos animales conoce (cuenta las hojas del árbol)."""
    if "respuesta" in nodo:
        return 1
    return contar_animales(nodo["si"]) + contar_animales(nodo["no"])


def es_si(texto: str) -> bool:
    return texto.strip().lower() in ("s", "si", "sí", "y", "yes")


def preguntar_si_no(pregunta: str, entrada=input) -> bool:
    while True:
        texto = entrada(f"{pregunta} (s/n): ").strip().lower()
        if texto in ("s", "si", "sí", "y", "yes", "n", "no"):
            return es_si(texto)
        print("Responde con s (sí) o n (no).")


def preguntar_texto(pregunta: str, entrada=input) -> str:
    while True:
        texto = entrada(pregunta).strip()
        if texto:
            return texto
        print("Escribe algo, porfa.")


def aprender(hoja: dict, entrada=input) -> None:
    """La IA falló: le pedimos al jugador que le enseñe.

    Cambiamos la hoja (por ejemplo "un perro") por una pregunta nueva con
    dos ramas: una lleva al animal nuevo y la otra al que ya conocía.
    """
    viejo = hoja["respuesta"]
    nuevo = preguntar_texto("¡Me ganaste! ¿En qué animal pensabas? (ej: una jirafa): ", entrada)
    pregunta = preguntar_texto(
        f"Escribe una pregunta de sí o no que diferencie a {nuevo} de {viejo}: ", entrada
    )
    pregunta = con_signos(pregunta)
    respuesta_nuevo = preguntar_si_no(f"Para {nuevo}, {pregunta}", entrada)
    ensenar(hoja, nuevo, pregunta, respuesta_nuevo)
    print(f"¡Gracias! Ahora ya conozco a {nuevo}. 🧠")


def con_signos(pregunta: str) -> str:
    """Asegura que la pregunta tenga ¿ y ?."""
    pregunta = pregunta.strip()
    if not pregunta.endswith("?"):
        pregunta += "?"
    if not pregunta.startswith("¿"):
        pregunta = "¿" + pregunta
    return pregunta


def ensenar(hoja: dict, nuevo: str, pregunta: str, respuesta_nuevo: bool) -> None:
    """Cambia la hoja (un animal) por una pregunta que separa al animal viejo del nuevo.

    La usan tanto la versión de terminal como la app con ventana.
    """
    viejo = hoja["respuesta"]
    hoja.clear()   # la hoja se convierte en pregunta (mismo diccionario)
    hoja["pregunta"] = con_signos(pregunta)
    hoja["si"] = {"respuesta": nuevo if respuesta_nuevo else viejo}
    hoja["no"] = {"respuesta": viejo if respuesta_nuevo else nuevo}


def jugar(arbol: dict, entrada=input) -> bool:
    """Una ronda. Devuelve True si la IA adivinó. Si falla, aprende (cambia `arbol`)."""
    nodo = arbol
    while "pregunta" in nodo:
        nodo = nodo["si"] if preguntar_si_no(nodo["pregunta"], entrada) else nodo["no"]

    if preguntar_si_no(f"¿Es {nodo['respuesta']}?", entrada):
        print("¡Adiviné! 😎")
        return True
    aprender(nodo, entrada)
    return False


def main(ruta: Path = ARCHIVO_MEMORIA) -> None:
    arbol = cargar(ruta)
    print("=== Adivinanzas ===")
    print(f"Conozco {contar_animales(arbol)} animales. Piensa en uno y yo lo adivino.")
    while True:
        input("\nCuando lo tengas, presiona Enter...")
        jugar(arbol)
        guardar(arbol, ruta)
        if not preguntar_si_no("\n¿Jugamos otra vez?"):
            print(f"¡Chao! Ya conozco {contar_animales(arbol)} animales.")
            break


if __name__ == "__main__":
    main()
