"""`python -m ia_juego` abre la app con ventana.
`python -m ia_juego terminal` abre la versión de terminal."""
import sys

if len(sys.argv) > 1 and sys.argv[1] == "terminal":
    from .menu import main
else:
    from .app import main

main()
