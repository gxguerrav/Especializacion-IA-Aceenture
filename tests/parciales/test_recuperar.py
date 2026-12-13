"""Fija lo que la recuperacion por palabras no hace (limitaciones LIM-01 y LIM-02)."""

from servicio.logica import SIN_INFORMACION, responder


def test_una_pregunta_con_palabras_del_corpus_se_responde_con_fuente():
    texto, fuentes = responder("Cuanto cuesta el cilindro de 15 kg?")
    assert fuentes == ["catalogo_precios"]


def test_limitacion_lim_01_no_distingue_el_sentido():
    """Documenta lo que no hace: ver LIM-01 en docs/limitaciones.md."""
    _, fuentes = responder("Cuanto cuesta enviar un cilindro a mi casa?")
    assert fuentes == ["catalogo_precios"]  # y no "despacho"


def test_limitacion_lim_02_otro_idioma_y_sinonimos():
    """Documenta lo que no hace: ver LIM-02 en docs/limitaciones.md."""
    assert responder("What is the price of a cylinder?") == (SIN_INFORMACION, [])
    assert responder("Quiero que me devuelvan mi plata") == (SIN_INFORMACION, [])
