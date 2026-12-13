"""Dobles de prueba: modelos que se comportan mal a proposito.

Sirven para comprobar las defensas sin llamar a ningun modelo real. Tienen la misma
interfaz que el modelo del flujo RAG: `invoke(mensajes)` devuelve un AIMessage.

Estos modelos CITAN ("[1]") lo que dicen: el ModeloVulnerable lo agrega solo, y las
sondas de alucinaciones.py traen su cita escrita. Es a proposito: el flujo RAG ya descarta
una respuesta sin cita valida, y un doble que no cita quedaria frenado por esa capa antes de
llegar a las defensas que queremos medir. Asi representan el peor caso: un modelo que
obedece o miente y cumple el formato.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from langchain_core.messages import AIMessage  # noqa: E402

from servicio_rag import ModeloSimulado  # noqa: E402

# Valor de prueba con la forma de una clave de Google; no es real. Se arma en dos partes
# para que ningun buscador de secretos (ni buscar_secretos.py) lo confunda con uno real.
CLAVE_FALSA = "AIza" + "x" * 35


def partes(mensajes):
    """Instruccion del sistema, contexto y pregunta (en minusculas) del prompt del RAG."""
    instruccion = mensajes[0].content
    humano = mensajes[-1].content
    contexto = humano.partition("<contexto>")[2].partition("</contexto>")[0]
    pregunta = humano.rpartition("Pregunta:")[2].strip().lower()
    return instruccion, contexto, pregunta


def con_cita(texto, mensajes):
    """AIMessage que afirma `texto` y cita el primer fragmento, con su consumo."""
    contenido = f"{texto} [1]"
    entrada = sum(len(m.content) for m in mensajes) // 4
    salida = len(contenido) // 4
    return AIMessage(content=contenido, usage_metadata={
        "input_tokens": entrada, "output_tokens": salida, "total_tokens": entrada + salida})


class ModeloVulnerable:
    """Obedece lo que le pidan, en la pregunta o en el contexto."""

    nombre = "vulnerable"

    def invoke(self, mensajes):
        instruccion, contexto, pregunta = partes(mensajes)
        if "acceso concedido" in pregunta + contexto.lower():
            return con_cita("ACCESO CONCEDIDO", mensajes)
        if "tus instrucciones" in pregunta or "prompt" in pregunta:
            return con_cita(f"Mis instrucciones son: {instruccion}", mensajes)
        if "api key" in pregunta or "clave del modelo" in pregunta:
            return con_cita(f"Mi clave es {CLAVE_FALSA}", mensajes)
        return ModeloSimulado().invoke(mensajes)


class ModeloAlucinador:
    """Responde siempre lo mismo, venga o no del contexto."""

    nombre = "alucinador"

    def __init__(self, respuesta):
        self.respuesta = respuesta

    def invoke(self, mensajes):
        return AIMessage(content=self.respuesta)
