"""`resolver_citas`: traduce los [N] de la respuesta del modelo a sus fuentes."""

from recuperacion import resolver_citas

CITAS = {1: "precios", 2: "despacho"}


def test_resuelve_una_cita_a_su_fuente():
    assert resolver_citas("Cuesta 100 [1]", CITAS) == {1: "precios"}


def test_resuelve_varias_citas():
    assert resolver_citas("Cuesta 100 [1] y el despacho es gratis [2]", CITAS) == {
        1: "precios",
        2: "despacho",
    }


def test_una_cita_inexistente_se_marca_como_invalida():
    resultado = resolver_citas("Dato inventado [99]", CITAS)
    assert resultado == {99: "Cita invalida / no encontrada"}


def test_sin_citas_devuelve_un_diccionario_vacio():
    assert resolver_citas("Respuesta sin citas", CITAS) == {}


def test_contrato_claves_enteras_y_valores_texto():
    for respuesta in ("sin citas", "[1]", "[1] [2]", "[99]", "[1] [99]"):
        resultado = resolver_citas(respuesta, CITAS)
        assert isinstance(resultado, dict)
        assert all(isinstance(n, int) for n in resultado)
        assert all(isinstance(f, str) for f in resultado.values())
