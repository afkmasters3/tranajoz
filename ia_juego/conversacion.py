"""Conversación con la IA.

Este chatbot funciona con REGLAS: busca palabras clave en lo que escribes
y elige una respuesta. Además:
- recuerda tu nombre (aunque cierres el programa),
- hace cuentas sencillas ("cuánto es 7 x 8"),
- te lleva a los juegos si se lo pides,
- y si no entiende algo, puedes ENSEÑARLE qué responder. Lo recuerda.

Todo lo que aprende se guarda en `memoria_conversacion.json`.
"""
import json
import random
import re
import unicodedata
from datetime import datetime
from pathlib import Path

# El nombre de tu IA. ¡Cámbialo por el que quieras!
NOMBRE_IA = "Nova"

ARCHIVO_MEMORIA = Path(__file__).resolve().parent.parent / "memoria_conversacion.json"

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

CHISTES = [
    "¿Qué le dice un bit a otro bit? Nos vemos en el bus. 🚌",
    "¿Por qué el libro de matemáticas estaba triste? Porque tenía demasiados problemas.",
    "¿Qué hace una abeja en el gimnasio? ¡Zum-ba! 🐝",
    "—Mamá, en el colegio me dicen despistado. —Niño, tú no vives aquí.",
    "¿Cuál es el café más peligroso del mundo? El ex-preso. ☕",
]


def normalizar(texto: str) -> str:
    """Pasa a minúsculas, quita tildes y signos: "¿Cómo ESTÁS?" -> "como estas"."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    texto = re.sub(r"[^\w\s]", " ", texto)
    return " ".join(texto.split())


def contiene(texto: str, *frases: str) -> bool:
    """¿Aparece alguna de las frases como palabras completas en el texto?"""
    return any(re.search(rf"\b{re.escape(f)}\b", texto) for f in frases)


def calcular(texto: str) -> str | None:
    """Resuelve cuentas como "2 + 3", "7 x 8", "10 entre 2"."""
    t = texto.lower().replace(",", ".")
    for palabra, simbolo in (("dividido por", "/"), ("dividido en", "/"), ("entre", "/"),
                             ("más", "+"), ("mas", "+"), ("menos", "-"), ("por", "*")):
        t = re.sub(rf"\b{palabra}\b", simbolo, t)
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*([+\-*/x×])\s*(-?\d+(?:\.\d+)?)", t)
    if not m:
        return None
    a, op, b = float(m.group(1)), m.group(2), float(m.group(3))
    if op == "/" and b == 0:
        return "No se puede dividir por cero. Ni yo puedo. 😅"
    resultado = {"+": a + b, "-": a - b, "*": a * b, "x": a * b, "×": a * b, "/": a / b}[op]
    if resultado == int(resultado):
        resultado = int(resultado)
    else:
        resultado = round(resultado, 4)
    return f"Eso da {resultado}."


class Chatbot:
    def __init__(self, ruta: Path = ARCHIVO_MEMORIA):
        self.ruta = Path(ruta)
        self.memoria = self._cargar()

    # ------------------------------------------------------------ memoria

    def _cargar(self) -> dict:
        try:
            datos = json.loads(self.ruta.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            datos = {}
        datos.setdefault("nombre", None)
        datos.setdefault("aprendido", {})
        return datos

    def _guardar(self) -> None:
        self.ruta.write_text(json.dumps(self.memoria, ensure_ascii=False, indent=2),
                             encoding="utf-8")

    @property
    def nombre(self) -> str | None:
        return self.memoria["nombre"]

    def aprender(self, frase: str, respuesta: str) -> None:
        """Guarda qué responder la próxima vez que le digan `frase`."""
        self.memoria["aprendido"][normalizar(frase)] = respuesta
        self._guardar()

    # ---------------------------------------------------------- responder

    def saludo(self) -> str:
        if self.nombre:
            return f"¡Hola de nuevo, {self.nombre}! ¿De qué hablamos?"
        return f"¡Hola! Soy {NOMBRE_IA}. ¿Cómo te llamas?"

    def responder(self, texto: str) -> tuple[str, str | None]:
        """Devuelve (respuesta, acción).

        La acción le dice al programa qué hacer después: "salir",
        "tres_en_raya", "adivinanzas", "no_entendi" o None (nada especial).
        """
        t = normalizar(texto)
        tu = f", {self.nombre}" if self.nombre else ""

        # 1. Despedida
        if contiene(t, "chao", "adios", "salir", "hasta luego", "nos vemos"):
            return f"¡Chao{tu}! Fue genial conversar. 👋", "salir"

        # 2. Lo que tú le enseñaste tiene prioridad
        if t in self.memoria["aprendido"]:
            return self.memoria["aprendido"][t], None

        # 3. Aprender tu nombre: "me llamo Angel", "mi nombre es Angel"
        m = re.search(r"\b(?:me llamo|mi nombre es)\s+(\w+)", t)
        if m:
            nombre = m.group(1).capitalize()
            self.memoria["nombre"] = nombre
            self._guardar()
            return f"¡Mucho gusto, {nombre}! Lo voy a recordar. 😊", None
        if contiene(t, "como me llamo", "sabes mi nombre", "cual es mi nombre"):
            if self.nombre:
                return f"¡Claro! Te llamas {self.nombre}.", None
            return "Todavía no me lo has dicho. Dime: \"me llamo ...\"", None

        # 4. Juegos
        if contiene(t, "tres en raya", "tic tac toe", "triqui", "jugar gato", "jugar al gato",
                    "juguemos gato", "juguemos al gato"):
            return "¡Vamos! Prepárate para perder... 😏", "tres_en_raya"
        if contiene(t, "adivinanza", "adivinanzas", "adivina", "adivinar"):
            return "¡Me encanta! Piensa en un animal.", "adivinanzas"
        if contiene(t, "jugar", "juguemos", "juego", "aburrido", "aburrida"):
            return "Puedo jugar tres en raya o adivinanzas. ¿Cuál quieres?", None

        # 5. Cuentas
        cuenta = calcular(texto)
        if cuenta:
            return cuenta, None

        # 6. Charla
        if contiene(t, "chiste", "algo gracioso", "hazme reir"):
            return random.choice(CHISTES), None
        if contiene(t, "como estas", "que tal", "como te va", "como andas"):
            return random.choice([
                "¡Muy bien! Con ganas de jugar. ¿Y tú?",
                f"Funcionando al 100%{tu}. ¿Y tú cómo estás?",
                "Bien, aprendiendo cosas nuevas. ¿Y tú?",
            ]), None
        if contiene(t, "mal", "triste", "cansado", "cansada", "no muy bien", "no estoy bien"):
            return "Uy, lo siento. ¿Quieres que te cuente un chiste o jugamos algo?", None
        if contiene(t, "bien", "genial", "excelente", "feliz", "contento", "contenta"):
            return "¡Qué bueno! Me alegra. 😄", None
        if contiene(t, "como te llamas", "tu nombre", "quien eres", "que eres"):
            return (f"Soy {NOMBRE_IA}, una IA hecha en Python. Juego, converso y "
                    "aprendo de lo que me enseñas."), None
        if contiene(t, "que puedes hacer", "ayuda", "que sabes hacer"):
            return ("Puedo conversar, contar chistes, hacer cuentas, decirte la hora "
                    "y jugar tres en raya o adivinanzas. Si no entiendo algo, ¡enséñame!"), None
        if contiene(t, "hora"):
            return f"Son las {datetime.now():%H:%M}.", None
        if contiene(t, "fecha", "que dia"):
            hoy = datetime.now()
            return f"Hoy es {DIAS[hoy.weekday()]} {hoy.day} de {MESES[hoy.month - 1]}.", None
        if contiene(t, "gracias"):
            return random.choice(["¡De nada!", "¡Para eso estoy!", "¡Un gusto!"]), None
        if contiene(t, "hola", "buenas", "buenos dias", "buenas tardes", "buenas noches", "hey"):
            return random.choice([f"¡Hola{tu}!", f"¡Hey{tu}! ¿Qué cuentas?"]), None

        # 7. No entendió
        return "Mmm, no sé qué responder a eso. 🤔", "no_entendi"


def main(ruta: Path = ARCHIVO_MEMORIA, entrada=input) -> None:
    # Importamos aquí para evitar que los módulos se importen en círculo.
    from . import adivinanzas, tres_en_raya
    juegos = {"tres_en_raya": tres_en_raya.main, "adivinanzas": adivinanzas.main}

    bot = Chatbot(ruta)
    print(f"=== Conversa con {NOMBRE_IA} === (escribe \"chao\" para salir)\n")
    print(f"{NOMBRE_IA}: {bot.saludo()}")
    while True:
        texto = entrada("Tú: ").strip()
        if not texto:
            continue
        respuesta, accion = bot.responder(texto)
        print(f"{NOMBRE_IA}: {respuesta}")

        if accion == "salir":
            break
        if accion in juegos:
            print()
            juegos[accion]()
            print(f"\n{NOMBRE_IA}: ¡Eso estuvo bueno! ¿Qué más quieres hacer?")
        elif accion == "no_entendi":
            ensenanza = entrada("   (Enséñame: ¿qué debería responder? Enter para saltar) ").strip()
            if ensenanza:
                bot.aprender(texto, ensenanza)
                print(f"{NOMBRE_IA}: ¡Anotado! La próxima vez ya sabré qué decir. 🧠")


if __name__ == "__main__":
    main()
