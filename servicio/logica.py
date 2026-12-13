"""Funcionalidad del servicio, sin nada de HTTP.

Conecta con lo construido en el Módulo 2:
  - `responder` usa el flujo RAG de `src/servicio_rag.py` (recuperar, filtrar, citar).
  - `estado_pedido` usa los pedidos simulados de `src/agente_con_herramientas.py`.

Y aplica las defensas del Bloque 43 en tres puntos de control:
  1. la pregunta, antes de nada (`seguridad.detectar_inyeccion`);
  2. el texto del modelo, limpio de lo interno y de claves (`seguridad.limpiar_salida`);
  3. la fundamentación: la respuesta debe apoyarse en los fragmentos recuperados
     (`fundamentacion.problemas_de_respaldo`). Si no, se sustituye por "sin información".
Los registros llevan la regla que saltó y longitudes o conteos, nunca el texto de la pregunta.

Modo del flujo RAG (variable de entorno SERVICIO_MODO):
  - "simulado" (por defecto): embeddings léxicos locales y modelo simulado; no necesita clave.
  - "real": Gemini; requiere GEMINI_API_KEY en el .env.

El flujo se construye la primera vez que se usa, no al importar: así el servicio arranca y
muestra /docs sin clave ni red.
"""

import logging
import sys
from pathlib import Path

from servicio import config, fundamentacion, seguridad
from servicio.errores import ModeloNoDisponible

SRC = str(Path(__file__).resolve().parent.parent / "src")

SIN_INFORMACION = "No tengo informacion suficiente y verificada para responder esto."

logger = logging.getLogger("servicio")

_consultar = None


def _preparar_ruta():
    if SRC not in sys.path:
        sys.path.insert(0, SRC)


def _obtener_consulta():
    """Crea el servicio RAG la primera vez que se necesita y lo reutiliza después."""
    global _consultar
    if config.modo() == "real":
        from dotenv import load_dotenv

        load_dotenv()
        if not config.modelo_configurado():
            # Falla a la vista (decision D-02): no se contesta con otro modelo sin avisar.
            raise ModeloNoDisponible("El modelo no esta disponible: falta GEMINI_API_KEY.")
    if _consultar is None:
        _preparar_ruta()
        from servicio_rag import crear_servicio

        _consultar = crear_servicio(config.modo())
    return _consultar


def _internos():
    """Textos que nunca deben salir hacia el usuario: las instrucciones del sistema."""
    _preparar_ruta()
    from logging_rag import PROMPT_SISTEMA

    return [PROMPT_SISTEMA]


def recuperar(pregunta):
    """Fragmentos {"fuente", "texto"} que el modelo recibiría para esta pregunta."""
    return _obtener_consulta()(pregunta)["fragmentos"]


def responder(pregunta):
    """Devuelve (texto, fuentes). Si no hay fuente verificable, o la respuesta no se apoya
    en los fragmentos recuperados, responde que no tiene información y la lista de fuentes
    va vacía, nunca una respuesta sin respaldo."""
    regla = seguridad.detectar_inyeccion(pregunta)
    if regla:
        logger.warning("pregunta rechazada regla=%s longitud=%d", regla, len(pregunta))
        return seguridad.RECHAZO, []

    resultado = _obtener_consulta()(pregunta)
    if not resultado["fuentes"]:
        return SIN_INFORMACION, []

    internos = _internos()
    # Primero la limpieza, para que la comprobación se haga sobre lo que realmente saldría.
    texto_modelo = seguridad.limpiar_salida(resultado["texto_modelo"], internos=internos)
    problemas = fundamentacion.problemas_de_respaldo(
        texto_modelo, resultado["fragmentos"], SIN_INFORMACION, exigir_citas=True
    )
    if problemas:
        codigos = ",".join(codigo for codigo, _ in problemas)
        logger.warning("respuesta sin respaldo codigos=%s", codigos)
        return SIN_INFORMACION, []

    logger.info("consulta atendida longitud=%d fuentes=%d", len(pregunta), len(resultado["fuentes"]))
    return seguridad.limpiar_salida(resultado["respuesta"], internos=internos), resultado["fuentes"]


def estado_pedido(pedido_id):
    """Estado del pedido simulado, o None si no existe (la capa HTTP lo traduce a 404)."""
    _preparar_ruta()
    from agente_con_herramientas import PEDIDOS

    pedido = PEDIDOS.get(pedido_id)
    return pedido["actual"] if pedido else None
