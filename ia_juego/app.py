"""La app con ventana: Nova, su avatar y los tres modos.

Usa tkinter, que viene incluido con Python (no hay que instalar nada).

Cómo está armada la ventana:

    +-------------+-------------------------------------+
    |   Avatar    |  [Conversar] [Tres en raya] [Adiv.] |  <- pestañas
    |   (Nova)    |                                     |
    |             |     contenido de la pestaña         |
    |  globo de   |                                     |
    |   texto     |                                     |
    +-------------+-------------------------------------+

Cada pestaña es una clase. Todas usan `app.decir(texto, expresion)` para que
Nova hable en el globo y cambie de cara. La lógica de cada juego NO está aquí:
se reutiliza la de tres_en_raya.py, adivinanzas.py y conversacion.py.
"""
import random
import tkinter as tk
from tkinter import ttk

from . import adivinanzas, tres_en_raya
from .avatar import Avatar
from .conversacion import NOMBRE_IA, Chatbot

FONDO = "#EEF2FF"
FUENTE = ("Segoe UI", 12)
FUENTE_GRANDE = ("Segoe UI", 16, "bold")
COLOR_X = "#3B55B5"
COLOR_O = "#E63E7A"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{NOMBRE_IA} · IA interactiva")
        self.geometry("920x600")
        self.minsize(820, 540)
        self.configure(bg=FONDO)

        estilo = ttk.Style(self)
        estilo.configure("TNotebook.Tab", font=("Segoe UI", 12, "bold"), padding=(14, 6))

        # --- Columna izquierda: avatar + globo de texto
        izquierda = tk.Frame(self, bg=FONDO, width=270)
        izquierda.pack(side="left", fill="y", padx=(16, 8), pady=16)
        izquierda.pack_propagate(False)

        self.avatar = Avatar(izquierda, tam=230, fondo=FONDO)
        self.avatar.pack(pady=(10, 0))
        tk.Label(izquierda, text=NOMBRE_IA, font=("Segoe UI", 20, "bold"),
                 bg=FONDO, fg="#3B55B5").pack()
        self.globo = tk.Label(izquierda, text="", font=FUENTE, bg="white", fg="#1B2340",
                              wraplength=230, justify="left", padx=12, pady=10,
                              relief="solid", bd=1)
        self.globo.pack(fill="x", pady=12)

        # --- Columna derecha: pestañas
        self.pestanas = ttk.Notebook(self)
        self.pestanas.pack(side="left", fill="both", expand=True, padx=(8, 16), pady=16)
        self.chat = PestanaChat(self)
        self.gato = PestanaTresEnRaya(self)
        self.adivinanzas = PestanaAdivinanzas(self)
        self.pestanas.add(self.chat, text="💬 Conversar")
        self.pestanas.add(self.gato, text="❌⭕ Tres en raya")
        self.pestanas.add(self.adivinanzas, text="❓ Adivinanzas")
        self.pestanas.bind("<<NotebookTabChanged>>", self._al_cambiar_pestana)

        self._volver_a_normal = None

    def decir(self, texto: str, expresion: str = "normal", dura_ms: int | None = 4000) -> None:
        """Nova dice algo en el globo y pone una cara. Después vuelve a la normal."""
        self.globo.config(text=texto)
        self.avatar.poner(expresion)
        if self._volver_a_normal:
            self.after_cancel(self._volver_a_normal)
            self._volver_a_normal = None
        if dura_ms and expresion != "normal":
            self._volver_a_normal = self.after(dura_ms, lambda: self.avatar.poner("normal"))

    def ir_a(self, pestana: tk.Widget) -> None:
        self.pestanas.select(pestana)

    def _al_cambiar_pestana(self, _evento=None) -> None:
        actual = self.nametowidget(self.pestanas.select())
        actual.al_entrar()


# ====================================================================== Chat

class PestanaChat(tk.Frame):
    def __init__(self, app: App):
        super().__init__(app.pestanas, bg="white")
        self.app = app
        self.bot = Chatbot()
        self.ensenando = None   # la frase que Nova no entendió y te pidió que le enseñes

        marco = tk.Frame(self, bg="white")
        marco.pack(fill="both", expand=True, padx=10, pady=(10, 0))
        self.historial = tk.Text(marco, font=FUENTE, wrap="word", state="disabled",
                                 bg="#F8F9FF", relief="flat", padx=10, pady=10)
        barra = ttk.Scrollbar(marco, command=self.historial.yview)
        self.historial.config(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self.historial.pack(side="left", fill="both", expand=True)
        self.historial.tag_config("nova", foreground="#3B55B5", font=("Segoe UI", 12, "bold"))
        self.historial.tag_config("tu", foreground="#E63E7A", font=("Segoe UI", 12, "bold"))

        abajo = tk.Frame(self, bg="white")
        abajo.pack(fill="x", padx=10, pady=10)
        self.entrada = tk.Entry(abajo, font=FUENTE, relief="solid", bd=1)
        self.entrada.pack(side="left", fill="x", expand=True, ipady=6)
        self.entrada.bind("<Return>", lambda _e: self.enviar())
        tk.Button(abajo, text="Enviar", font=FUENTE, bg="#3B55B5", fg="white",
                  relief="flat", padx=16, command=self.enviar).pack(side="left", padx=(8, 0))

        self.saludado = False

    def al_entrar(self) -> None:
        if not self.saludado:
            self.saludado = True
            self.nova_dice(self.bot.saludo(), "feliz")
        self.entrada.focus_set()

    def escribir(self, quien: str, texto: str, etiqueta: str) -> None:
        self.historial.config(state="normal")
        self.historial.insert("end", f"{quien}: ", etiqueta)
        self.historial.insert("end", texto + "\n\n")
        self.historial.config(state="disabled")
        self.historial.see("end")

    def nova_dice(self, texto: str, expresion: str = "normal") -> None:
        self.escribir(NOMBRE_IA, texto, "nova")
        self.app.decir(texto, expresion)

    def enviar(self) -> None:
        texto = self.entrada.get().strip()
        if not texto:
            return
        self.entrada.delete(0, "end")
        self.escribir("Tú", texto, "tu")

        # ¿Estábamos enseñándole algo?
        if self.ensenando is not None:
            frase, self.ensenando = self.ensenando, None
            if texto.lower() in ("saltar", "no se", "no sé", "nada"):
                self.nova_dice("Ok, lo dejamos para otro día.", "normal")
            else:
                self.bot.aprender(frase, texto)
                self.nova_dice("¡Anotado! La próxima vez ya sabré qué decir. 🧠", "feliz")
            return

        respuesta, accion = self.bot.responder(texto)
        if accion == "no_entendi":
            self.nova_dice(respuesta + " Enséñame: escribe qué debería responder "
                           "(o escribe \"saltar\").", "pensando")
            self.ensenando = texto
        elif accion == "tres_en_raya":
            self.nova_dice(respuesta, "feliz")
            self.after(800, lambda: self.app.ir_a(self.app.gato))
        elif accion == "adivinanzas":
            self.nova_dice(respuesta, "feliz")
            self.after(800, lambda: self.app.ir_a(self.app.adivinanzas))
        elif accion == "salir":
            self.nova_dice(respuesta + " (Para salir, cierra la ventana.)", "triste")
        else:
            triste = any(p in respuesta.lower() for p in ("lo siento", "no se puede"))
            self.nova_dice(respuesta, "triste" if triste else "feliz")


# ============================================================ Tres en raya

class PestanaTresEnRaya(tk.Frame):
    def __init__(self, app: App):
        super().__init__(app.pestanas, bg="white")
        self.app = app
        self.marcador = {"tu": 0, "nova": 0, "empates": 0}
        self.nivel = tk.StringVar(value="dificil")
        self.empieza_nova = tk.BooleanVar(value=False)

        arriba = tk.Frame(self, bg="white")
        arriba.pack(pady=(14, 6))
        tk.Label(arriba, text="Nivel:", font=FUENTE, bg="white").pack(side="left")
        for valor, texto in (("facil", "Fácil"), ("dificil", "Difícil")):
            tk.Radiobutton(arriba, text=texto, variable=self.nivel, value=valor,
                           font=FUENTE, bg="white").pack(side="left")
        tk.Checkbutton(arriba, text="Empieza Nova", variable=self.empieza_nova,
                       font=FUENTE, bg="white").pack(side="left", padx=(16, 0))
        tk.Button(arriba, text="Nueva partida", font=FUENTE, bg="#3B55B5", fg="white",
                  relief="flat", padx=12, command=self.nueva_partida).pack(side="left", padx=(16, 0))

        self.texto_marcador = tk.Label(self, font=FUENTE, bg="white")
        self.texto_marcador.pack(pady=(0, 8))

        tablero = tk.Frame(self, bg="#1B2340")
        tablero.pack()
        self.botones = []
        for i in range(9):
            b = tk.Button(tablero, text="", font=("Segoe UI", 34, "bold"), width=3, height=1,
                          relief="flat", bg="white", activebackground="#E3E8FF",
                          command=lambda i=i: self.click(i))
            b.grid(row=i // 3, column=i % 3, padx=3, pady=3)
            self.botones.append(b)

        self.actualizar_marcador()
        self.nueva_partida(hablar=False)

    def al_entrar(self) -> None:
        if not any(c != tres_en_raya.VACIA for c in self.tablero):
            self.app.decir("¡Tú eres la X! Haz tu jugada.", "feliz")

    def actualizar_marcador(self) -> None:
        m = self.marcador
        self.texto_marcador.config(
            text=f"Tú: {m['tu']}    {NOMBRE_IA}: {m['nova']}    Empates: {m['empates']}")

    def nueva_partida(self, hablar: bool = True) -> None:
        self.tablero = tres_en_raya.tablero_nuevo()
        self.partida = getattr(self, "partida", 0) + 1
        self.terminada = False
        self.turno_humano = not self.empieza_nova.get()
        for b in self.botones:
            b.config(text="", state="normal", bg="white")
        if not self.turno_humano:
            self.turno_ia()
        elif hablar:
            self.app.decir("¡Nueva partida! Empiezas tú.", "feliz")

    def poner(self, i: int, ficha: str) -> None:
        self.tablero[i] = ficha
        self.botones[i].config(text=ficha, fg=COLOR_X if ficha == "X" else COLOR_O,
                               disabledforeground=COLOR_X if ficha == "X" else COLOR_O)

    def click(self, i: int) -> None:
        if self.terminada or not self.turno_humano or self.tablero[i] != tres_en_raya.VACIA:
            return
        self.poner(i, "X")
        if not self.revisar_fin():
            self.turno_ia()

    def turno_ia(self) -> None:
        self.turno_humano = False
        self.app.decir(random.choice(["Mmm, déjame pensar...", "Calculando...", "Interesante..."]),
                       "pensando", dura_ms=None)
        # Una pausa para que se note que "piensa".
        self.after(700, lambda p=self.partida: self.jugar_ia(p))

    def jugar_ia(self, partida: int) -> None:
        if partida != self.partida:   # se empezó otra partida mientras pensaba
            return
        if tres_en_raya.casillas_libres(self.tablero) == list(range(9)):
            # Con el tablero vacío, minimax tarda unos segundos y todas las jugadas
            # empatan con juego perfecto: elegimos una esquina o el centro.
            casilla = random.choice([0, 2, 4, 6, 8])
        else:
            casilla = tres_en_raya.NIVELES[self.nivel.get()](self.tablero, "O")
        self.poner(casilla, "O")
        if not self.revisar_fin():
            self.turno_humano = True
            self.app.decir("Tu turno.", "normal")

    def revisar_fin(self) -> bool:
        resultado = tres_en_raya.ganador(self.tablero)
        if resultado is None:
            return False
        self.terminada = True
        if resultado != "empate":   # pintar la línea ganadora
            for linea in tres_en_raya.LINEAS:
                if all(self.tablero[j] == resultado for j in linea):
                    for j in linea:
                        self.botones[j].config(bg="#FFE8A3")
        if resultado == "X":
            self.marcador["tu"] += 1
            self.app.decir("¡Me ganaste! Buena jugada. 😢", "triste", dura_ms=None)
        elif resultado == "O":
            self.marcador["nova"] += 1
            self.app.decir("¡Gané yo! 😎 ¿Otra?", "feliz", dura_ms=None)
        else:
            self.marcador["empates"] += 1
            self.app.decir("¡Empate! Estuvo reñido.", "sorprendido")
        self.actualizar_marcador()
        return True


# ============================================================= Adivinanzas

class PestanaAdivinanzas(tk.Frame):
    def __init__(self, app: App):
        super().__init__(app.pestanas, bg="white")
        self.app = app
        self.arbol = adivinanzas.cargar()
        self.nodo = None
        self.fase = "inicio"   # inicio -> preguntando -> adivinando -> (aprendiendo)

        self.contador = tk.Label(self, font=FUENTE, bg="white", fg="#555")
        self.contador.pack(pady=(18, 0))
        self.pregunta = tk.Label(self, font=FUENTE_GRANDE, bg="white", fg="#1B2340",
                                 wraplength=520, height=3)
        self.pregunta.pack(pady=10)

        botones = tk.Frame(self, bg="white")
        botones.pack()
        estilo = dict(font=FUENTE_GRANDE, fg="white", relief="flat", width=6)
        self.boton_si = tk.Button(botones, text="Sí", bg="#2A9D8F", **estilo,
                                  command=lambda: self.responder(True))
        self.boton_no = tk.Button(botones, text="No", bg="#E63E7A", **estilo,
                                  command=lambda: self.responder(False))
        self.boton_si.pack(side="left", padx=8)
        self.boton_no.pack(side="left", padx=8)
        self.boton_empezar = tk.Button(self, text="¡Empezar!", font=FUENTE_GRANDE, bg="#3B55B5",
                                       fg="white", relief="flat", padx=20, command=self.empezar)
        self.boton_empezar.pack(pady=16)

        # Formulario para enseñarle un animal nuevo (oculto al principio)
        self.form = tk.Frame(self, bg="#F8F9FF", padx=16, pady=12)
        tk.Label(self.form, text="¿En qué animal pensabas? (ej: una jirafa)",
                 font=FUENTE, bg="#F8F9FF").pack(anchor="w")
        self.e_animal = tk.Entry(self.form, font=FUENTE, width=40)
        self.e_animal.pack(anchor="w", pady=(0, 8), ipady=3)
        self.texto_pregunta_nueva = tk.Label(self.form, font=FUENTE, bg="#F8F9FF",
                                             wraplength=500, justify="left")
        self.texto_pregunta_nueva.pack(anchor="w")
        self.e_pregunta = tk.Entry(self.form, font=FUENTE, width=40)
        self.e_pregunta.pack(anchor="w", pady=(0, 8), ipady=3)
        fila = tk.Frame(self.form, bg="#F8F9FF")
        fila.pack(anchor="w")
        tk.Label(fila, text="Para tu animal, la respuesta es:", font=FUENTE,
                 bg="#F8F9FF").pack(side="left")
        self.resp_nuevo = tk.BooleanVar(value=True)
        tk.Radiobutton(fila, text="Sí", variable=self.resp_nuevo, value=True,
                       font=FUENTE, bg="#F8F9FF").pack(side="left")
        tk.Radiobutton(fila, text="No", variable=self.resp_nuevo, value=False,
                       font=FUENTE, bg="#F8F9FF").pack(side="left")
        tk.Button(self.form, text="Enseñar a Nova", font=FUENTE, bg="#3B55B5", fg="white",
                  relief="flat", padx=12, command=self.ensenar).pack(anchor="w", pady=(10, 0))

        self.mostrar_inicio()

    def al_entrar(self) -> None:
        if self.fase == "inicio":
            self.app.decir("Piensa en un animal y presiona ¡Empezar!", "feliz")

    def mostrar_inicio(self) -> None:
        self.fase = "inicio"
        self.contador.config(text=f"Conozco {adivinanzas.contar_animales(self.arbol)} animales")
        self.pregunta.config(text="Piensa en un animal... ¡yo lo adivino!")
        self.boton_si.config(state="disabled")
        self.boton_no.config(state="disabled")
        self.boton_empezar.pack(pady=16)
        self.form.pack_forget()

    def empezar(self) -> None:
        self.nodo = self.arbol
        self.fase = "preguntando"
        self.boton_empezar.pack_forget()
        self.boton_si.config(state="normal")
        self.boton_no.config(state="normal")
        self.mostrar_nodo()

    def mostrar_nodo(self) -> None:
        if "pregunta" in self.nodo:
            self.pregunta.config(text=self.nodo["pregunta"])
            self.app.decir("Mmm...", "pensando", dura_ms=None)
        else:
            self.fase = "adivinando"
            self.pregunta.config(text=f"¿Es {self.nodo['respuesta']}?")
            self.app.decir("¡Creo que ya sé!", "feliz", dura_ms=None)

    def responder(self, si: bool) -> None:
        if self.fase == "preguntando":
            self.nodo = self.nodo["si"] if si else self.nodo["no"]
            self.mostrar_nodo()
        elif self.fase == "adivinando":
            if si:
                self.app.decir("¡Adiviné! 😎 ¿Jugamos otra?", "feliz")
                self.mostrar_inicio()
            else:
                self.pedir_ensenanza()

    def pedir_ensenanza(self) -> None:
        self.fase = "aprendiendo"
        self.boton_si.config(state="disabled")
        self.boton_no.config(state="disabled")
        viejo = self.nodo["respuesta"]
        self.pregunta.config(text="¡Me ganaste! Enséñame:")
        self.texto_pregunta_nueva.config(
            text=f"Escribe una pregunta de sí o no que lo diferencie de {viejo}:")
        self.e_animal.delete(0, "end")
        self.e_pregunta.delete(0, "end")
        self.resp_nuevo.set(True)
        self.form.pack(fill="x", padx=30, pady=10)
        self.e_animal.focus_set()
        self.app.decir("¡No puede ser! ¿Qué animal era?", "sorprendido", dura_ms=None)

    def ensenar(self) -> None:
        nuevo = self.e_animal.get().strip()
        pregunta = self.e_pregunta.get().strip()
        if not nuevo or not pregunta:
            self.app.decir("Me falta el animal o la pregunta. 🙏", "triste")
            return
        adivinanzas.ensenar(self.nodo, nuevo, pregunta, self.resp_nuevo.get())
        adivinanzas.guardar(self.arbol)
        self.app.decir(f"¡Gracias! Ahora ya conozco a {nuevo}. 🧠", "feliz")
        self.mostrar_inicio()


def main() -> None:
    app = App()
    app.after(100, app._al_cambiar_pestana)   # saluda al abrir
    app.mainloop()


if __name__ == "__main__":
    main()
