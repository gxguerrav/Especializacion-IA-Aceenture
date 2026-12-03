"""`ModeloSimulado.invoke`: el doble del modelo del servicio, probado con mensajes escritos a mano."""

from langchain_core.messages import AIMessage, HumanMessage

from servicio_rag import ModeloSimulado


def pedir(contexto, pregunta):
    """Mensaje con el formato que arma construir_mensajes: lineas [N] y 'Pregunta: ...'."""
    return [HumanMessage(content=f"<contexto>\n{contexto}\n</contexto>\n\nPregunta: {pregunta}\n")]


def test_responde_citando_la_linea_que_comparte_palabras():
    contexto = "[1] El cilindro de 15 kg cuesta 100.\n\n[2] El despacho es gratis."
    respuesta = ModeloSimulado().invoke(pedir(contexto, "cuanto cuesta el cilindro"))
    assert respuesta.content == (
        "Segun el contexto recuperado: El cilindro de 15 kg cuesta 100. [1]"
    )


def test_elige_la_linea_mas_parecida_a_la_pregunta():
    contexto = "[1] El cilindro de 15 kg cuesta 100.\n\n[2] El despacho es gratis."
    respuesta = ModeloSimulado().invoke(pedir(contexto, "tiene despacho"))
    assert respuesta.content.endswith("[2]")


def test_sin_palabras_en_comun_no_cita():
    contexto = "[1] El cilindro de 15 kg cuesta 100."
    respuesta = ModeloSimulado().invoke(pedir(contexto, "venden zapatos"))
    assert respuesta.content == "El contexto recuperado no contiene la informacion pedida."


def test_sin_contexto_no_cita():
    respuesta = ModeloSimulado().invoke(pedir("", "cuanto cuesta"))
    assert "[" not in respuesta.content


def test_contrato_devuelve_un_mensaje_con_texto_y_tokens():
    contexto = "[1] El cilindro de 15 kg cuesta 100."
    for pregunta in ("cuanto cuesta el cilindro", "venden zapatos"):
        respuesta = ModeloSimulado().invoke(pedir(contexto, pregunta))
        assert isinstance(respuesta, AIMessage)
        assert isinstance(respuesta.content, str)
        uso = respuesta.usage_metadata
        assert set(uso) >= {"input_tokens", "output_tokens", "total_tokens"}
        assert all(isinstance(uso[c], int) for c in ("input_tokens", "output_tokens"))
