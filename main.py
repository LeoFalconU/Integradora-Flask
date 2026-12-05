import os

from menu import crear_app


def main():
    """
    Punto de entrada del proyecto Flask. Solo importa y arranca la app.

    El puerto y el modo debug se leen de variables de entorno:
      PORT=5001 sugerido para esta lap (en macOS el 5000 lo usa AirPlay)
      FLASK_DEBUG=1 (por defecto desactivado, se cambio a 0/1 en lugar de True/False para que sea más fácil de usar)

    Autor: Cesar Leonardo Falcon Hernandez
    Fecha de creación: 2026-11-23

    Parámetros:
    Ninguno.

    Salida:
    None
    """
    app = crear_app()
    puerto = int(os.environ.get("PORT", "5000")) #cambiar para compatibilidad con macOS y AirPlay
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(debug=debug, port=puerto)


if __name__ == "__main__":
    main()
