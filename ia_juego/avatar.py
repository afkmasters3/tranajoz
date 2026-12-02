"""El avatar de Nova, dibujado con código.

Es un Canvas de tkinter: dibujamos figuras (óvalos, líneas, arcos,
polígonos) y las borramos y redibujamos cuando cambia la expresión.

Todas las coordenadas están pensadas para un lienzo de 220 x 220 y se
multiplican por `self.k` para que el avatar pueda tener otro tamaño.

Expresiones: "normal", "feliz", "triste", "pensando", "sorprendido".
Además parpadea solo cada pocos segundos.

(Más adelante cambiaremos este dibujo por pixel art.)
"""
import random
import tkinter as tk

COLOR_CABEZA = "#6C8EF5"
COLOR_BORDE = "#3B55B5"
COLOR_PANTALLA = "#1B2340"
COLOR_OJOS = "#7CF7FF"
COLOR_MEJILLAS = "#FF8FB1"
COLOR_ANTENA = "#FFD166"

EXPRESIONES = ("normal", "feliz", "triste", "pensando", "sorprendido")


class Avatar(tk.Canvas):
    def __init__(self, master, tam: int = 220, fondo: str = "#EEF2FF"):
        super().__init__(master, width=tam, height=tam, bg=fondo, highlightthickness=0)
        self.k = tam / 220
        self.expresion = "normal"
        self.ojos_cerrados = False
        self.dibujar()
        self.after(2500, self._parpadear)

    # ------------------------------------------------------------ público

    def poner(self, expresion: str) -> None:
        """Cambia la cara: avatar.poner("feliz")."""
        if expresion not in EXPRESIONES:
            expresion = "normal"
        self.expresion = expresion
        self.dibujar()

    # ------------------------------------------------------------ ayudas

    def _c(self, *puntos):
        """Escala coordenadas del lienzo de 220 al tamaño real."""
        return [p * self.k for p in puntos]

    def _rect_redondeado(self, x1, y1, x2, y2, r, **opciones):
        puntos = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
                  x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        return self.create_polygon(self._c(*puntos), smooth=True, **opciones)

    def _parpadear(self) -> None:
        self.ojos_cerrados = True
        self.dibujar()

        def abrir():
            self.ojos_cerrados = False
            self.dibujar()

        self.after(140, abrir)
        self.after(random.randint(2000, 5000), self._parpadear)

    # ------------------------------------------------------------ dibujo

    def dibujar(self) -> None:
        self.delete("all")
        e = self.expresion
        ancho = max(2, int(4 * self.k))

        # Antena (la bolita se pone amarilla brillante cuando piensa)
        self.create_line(self._c(110, 32, 110, 56), fill=COLOR_BORDE, width=ancho)
        color_bola = "#FFB703" if e == "pensando" else COLOR_ANTENA
        self.create_oval(self._c(100, 16, 120, 36), fill=color_bola, outline=COLOR_BORDE, width=2)

        # Orejas y cabeza
        self._rect_redondeado(26, 98, 44, 142, 6, fill=COLOR_BORDE, outline="")
        self._rect_redondeado(176, 98, 194, 142, 6, fill=COLOR_BORDE, outline="")
        self._rect_redondeado(38, 54, 182, 188, 30, fill=COLOR_CABEZA, outline=COLOR_BORDE, width=3)
        # Pantalla (la cara)
        self._rect_redondeado(54, 72, 166, 172, 22, fill=COLOR_PANTALLA, outline="")

        self._dibujar_ojos(e, ancho)
        self._dibujar_boca(e, ancho)

        if e == "feliz":
            self.create_oval(self._c(62, 126, 80, 138), fill=COLOR_MEJILLAS, outline="")
            self.create_oval(self._c(140, 126, 158, 138), fill=COLOR_MEJILLAS, outline="")
        if e == "pensando":   # puntitos de "estoy pensando"
            for i, (x, y) in enumerate(((150, 40), (168, 26), (190, 12))):
                r = 3 + i * 2
                self.create_oval(self._c(x - r, y - r, x + r, y + r), fill="white", outline=COLOR_BORDE)

    def _dibujar_ojos(self, e: str, ancho: int) -> None:
        for x in (86, 134):
            if self.ojos_cerrados:
                self.create_line(self._c(x - 11, 108, x + 11, 108), fill=COLOR_OJOS, width=ancho)
            elif e == "feliz":        # ojos sonrientes: ∩ ∩
                self.create_arc(self._c(x - 12, 98, x + 12, 120), start=0, extent=180,
                                style=tk.ARC, outline=COLOR_OJOS, width=ancho)
            elif e == "triste":       # ojos chicos y cejas caídas
                self.create_oval(self._c(x - 7, 104, x + 7, 118), fill=COLOR_OJOS, outline="")
                lado = -1 if x < 110 else 1
                self.create_line(self._c(x - 12, 94 - 5 * lado, x + 12, 94 + 5 * lado),
                                 fill=COLOR_OJOS, width=ancho)
            elif e == "pensando":     # miran hacia arriba, a un lado
                self.create_oval(self._c(x - 10, 94, x + 10, 116), outline=COLOR_OJOS, width=2)
                self.create_oval(self._c(x + 1, 96, x + 9, 105), fill=COLOR_OJOS, outline="")
            elif e == "sorprendido":  # ojos grandes
                self.create_oval(self._c(x - 14, 92, x + 14, 122), fill=COLOR_OJOS, outline="")
                self.create_oval(self._c(x - 5, 101, x + 5, 112), fill=COLOR_PANTALLA, outline="")
            else:                     # normal
                self.create_oval(self._c(x - 10, 97, x + 10, 119), fill=COLOR_OJOS, outline="")

    def _dibujar_boca(self, e: str, ancho: int) -> None:
        if e == "feliz":          # sonrisa grande (mitad de abajo de un óvalo, rellena)
            self.create_arc(self._c(86, 122, 134, 160), start=180, extent=180,
                            style=tk.CHORD, fill=COLOR_OJOS, outline="")
        elif e == "triste":       # mitad de arriba: boca hacia abajo
            self.create_arc(self._c(92, 142, 128, 166), start=20, extent=140,
                            style=tk.ARC, outline=COLOR_OJOS, width=ancho)
        elif e == "pensando":     # boca chueca
            self.create_line(self._c(96, 152, 112, 150, 124, 146), fill=COLOR_OJOS,
                             width=ancho, smooth=True)
        elif e == "sorprendido":  # boca en "o"
            self.create_oval(self._c(101, 138, 119, 160), outline=COLOR_OJOS, width=ancho)
        else:                     # sonrisa suave
            self.create_arc(self._c(92, 128, 128, 156), start=200, extent=140,
                            style=tk.ARC, outline=COLOR_OJOS, width=ancho)
