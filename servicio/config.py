"""Configuración del servicio leída desde variables de entorno.

Nada se lee al importar el módulo: cada valor se consulta cuando alguien lo pide, así el
servicio arranca (y muestra /docs y /salud) aunque no haya clave.
"""

import os


class ConfiguracionIncompleta(Exception):
    """Falta una variable de entorno obligatoria."""


def entorno():
    """Dato de configuración: no es secreto, tiene valor por omisión."""
    return os.environ.get("ENTORNO", "desarrollo")


def modo():
    """Modo del flujo RAG: 'simulado' (sin clave ni red) o 'real' (Gemini)."""
    return os.environ.get("SERVICIO_MODO", "simulado")


def modelo_configurado():
    """Dice si hay clave, nunca cuál es."""
    return bool(os.environ.get("GEMINI_API_KEY"))


def clave_modelo():
    """Devuelve la clave solo cuando se necesita, nunca al importar."""
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    return clave
