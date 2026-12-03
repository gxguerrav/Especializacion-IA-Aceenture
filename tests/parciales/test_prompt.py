"""`construir_mensajes`: arma los mensajes del modelo. Los fragmentos se escriben a mano."""

from collections import namedtuple

from langchain_core.messages import HumanMessage, SystemMessage

from logging_rag import construir_mensajes

Doc = namedtuple("Doc", "contenido fuente")

PRECIOS = Doc("El cilindro de 15 kg cuesta 100.", "precios")
DESPACHO = Doc("El despacho es gratis sobre 50.", "despacho")


def test_el_prompt_incluye_la_pregunta_y_el_contexto():
    mensajes, _ = construir_mensajes("cuanto cuesta?", [PRECIOS])
    usuario = mensajes[-1].content
    assert "cuanto cuesta?" in usuario
    assert "El cilindro de 15 kg cuesta 100." in usuario


def test_varios_fragmentos_van_numerados_uno_por_linea():
    mensajes, _ = construir_mensajes("hola", [PRECIOS, DESPACHO])
    lineas = mensajes[-1].content.splitlines()
    assert "[1] El cilindro de 15 kg cuesta 100." in lineas
    assert "[2] El despacho es gratis sobre 50." in lineas


def test_las_citas_asocian_cada_numero_con_su_fuente():
    _, citas = construir_mensajes("hola", [PRECIOS, DESPACHO])
    assert citas == {1: "precios", 2: "despacho"}


def test_sin_documentos_no_hay_citas():
    mensajes, citas = construir_mensajes("hola", [])
    assert citas == {}
    assert "hola" in mensajes[-1].content


def test_contrato_dos_mensajes_con_roles_y_citas_numericas():
    for docs in ([], [PRECIOS], [PRECIOS, DESPACHO]):
        mensajes, citas = construir_mensajes("pregunta", docs)
        assert isinstance(mensajes, list) and len(mensajes) == 2
        assert isinstance(mensajes[0], SystemMessage)
        assert isinstance(mensajes[1], HumanMessage)
        assert all(isinstance(m.content, str) for m in mensajes)
        assert isinstance(citas, dict)
        assert all(isinstance(n, int) and isinstance(f, str) for n, f in citas.items())
