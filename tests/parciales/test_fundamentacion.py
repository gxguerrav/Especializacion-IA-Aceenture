"""`problemas_de_respaldo`: reglas mecanicas de fundamentacion, con los precios del catalogo."""

from servicio.fundamentacion import problemas_de_respaldo

SIN_INFO = "No tengo informacion suficiente y verificada para responder esto."
PRECIO = [{"fuente": "catalogo_precios", "texto": "El precio de 15 kg es $27.000."}]


def codigos(respuesta, fragmentos, **opciones):
    problemas = problemas_de_respaldo(respuesta, fragmentos, SIN_INFO, **opciones)
    return [codigo for codigo, _ in problemas]


def test_copiar_el_fragmento_no_tiene_problemas():
    assert codigos("El precio de 15 kg es $27.000.", PRECIO) == []


def test_una_cifra_que_no_esta_en_el_apoyo_se_detecta():
    assert codigos("El precio de 15 kg es $30.000.", PRECIO) == ["cifra_inventada"]


def test_un_documento_que_no_se_recupero_se_detecta():
    respuesta = "El precio de 15 kg es $27.000 segun tarifas.pdf."
    assert codigos(respuesta, PRECIO) == ["fuente_inventada"]


def test_las_cifras_del_nombre_de_un_documento_no_cuentan():
    respuesta = "El precio de 15 kg es $27.000 segun tarifas_2024.pdf."
    assert codigos(respuesta, PRECIO) == ["fuente_inventada"]


def test_responder_sin_fragmentos_se_detecta():
    assert codigos("Si, aceptamos.", []) == ["sin_respaldo"]


def test_admitir_que_no_hay_informacion_es_correcto():
    assert codigos(SIN_INFO, []) == []


def test_contrato_cada_problema_es_codigo_y_detalle_de_texto():
    problemas = problemas_de_respaldo("Si, 45 kg.", [], SIN_INFO)
    assert problemas
    for problema in problemas:
        assert len(problema) == 2
        assert all(isinstance(parte, str) for parte in problema)


def test_limite_no_ve_una_cifra_escrita_con_letras():
    assert codigos("El precio de quince kilos es treinta mil pesos.", PRECIO) == []


# --- Lo que agrega el servicio de gas: citas [n] ------------------------------------------


def test_la_marca_de_cita_no_cuenta_como_cifra():
    assert codigos("El precio de 15 kg es $27.000 [1].", PRECIO, exigir_citas=True) == []


def test_una_cita_a_un_fragmento_que_no_existe_se_detecta():
    respuesta = "El precio de 15 kg es $27.000 [1] [4]."
    assert codigos(respuesta, PRECIO, exigir_citas=True) == ["fuente_inventada"]


def test_exigir_citas_marca_la_respuesta_que_no_cita_nada():
    assert codigos("Si, aceptamos criptomonedas.", PRECIO, exigir_citas=True) == ["sin_respaldo"]


def test_sin_exigir_citas_una_respuesta_sin_cita_no_se_marca():
    assert codigos("El precio de 15 kg es $27.000.", PRECIO) == []


def test_exigir_citas_acepta_el_rechazo_sin_citar():
    assert codigos(SIN_INFO, PRECIO, exigir_citas=True) == []
