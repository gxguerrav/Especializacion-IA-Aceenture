"""`logica.responder` con un servicio RAG de mentira: no se indexa ni se llama a ningun modelo."""

import pytest

from servicio import logica


def servicio_falso(resultado):
    """Doble de respuesta fija: ignora la pregunta y devuelve `resultado`."""
    return lambda pregunta: resultado


@pytest.fixture(autouse=True)
def sin_servicio_real(monkeypatch):
    monkeypatch.setattr(logica, "_consultar", None)


def test_con_fuentes_devuelve_la_respuesta_y_las_fuentes(monkeypatch):
    monkeypatch.setattr(
        logica, "_consultar",
        servicio_falso({"respuesta": "Cuesta 100.", "fuentes": ["precios"]}),
    )
    assert logica.responder("cuanto cuesta") == ("Cuesta 100.", ["precios"])


def test_sin_fuentes_responde_que_no_tiene_informacion(monkeypatch):
    monkeypatch.setattr(
        logica, "_consultar",
        servicio_falso({"respuesta": "Inventado.", "fuentes": []}),
    )
    assert logica.responder("algo raro") == (logica.SIN_INFORMACION, [])


def test_sin_fuentes_nunca_entrega_el_texto_del_modelo(monkeypatch):
    monkeypatch.setattr(
        logica, "_consultar",
        servicio_falso({"respuesta": "Inventado.", "fuentes": []}),
    )
    texto, _ = logica.responder("algo raro")
    assert "Inventado" not in texto


def test_pasa_la_pregunta_al_servicio(monkeypatch):
    recibidas = []

    def espia(pregunta):
        recibidas.append(pregunta)
        return {"respuesta": "ok", "fuentes": ["x"]}

    monkeypatch.setattr(logica, "_consultar", espia)
    logica.responder("hola mundo")
    assert recibidas == ["hola mundo"]


def test_contrato_devuelve_texto_y_lista_de_textos(monkeypatch):
    casos = (
        {"respuesta": "a", "fuentes": ["f1", "f2"]},
        {"respuesta": "a", "fuentes": []},
    )
    for resultado in casos:
        monkeypatch.setattr(logica, "_consultar", servicio_falso(resultado))
        texto, fuentes = logica.responder("pregunta")
        assert isinstance(texto, str)
        assert isinstance(fuentes, list)
        assert all(isinstance(f, str) for f in fuentes)
