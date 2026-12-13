"""Pruebas del ensayo de la demostracion (no arrancan ningun servicio)."""

import ensayo_demo as e


def test_cada_paso_trae_lo_necesario():
    ids = [p["id"] for p in e.PASOS]
    assert ids == [f"PASO-{i}" for i in range(1, 8)]
    for p in e.PASOS:
        for campo in ("titulo", "dices", "servidor", "peticion", "estado", "contiene"):
            assert p[campo], f"{p['id']}: falta {campo}"
        assert p["servidor"] in e.PUERTOS


def test_un_paso_con_la_respuesta_esperada_pasa():
    paso = e.PASOS[1]
    ok, _ = e.evaluar(paso, 200, '{"respuesta":"$27.000","fuentes":["catalogo_precios"]}', 0.1)
    assert ok


def test_un_estado_distinto_falla():
    ok, evidencia = e.evaluar(e.PASOS[2], 500, "en camino", 0.1)
    assert not ok
    assert "500" in evidencia


def test_un_texto_ausente_falla():
    ok, evidencia = e.evaluar(e.PASOS[2], 200, "otra cosa", 0.1)
    assert not ok
    assert "en camino" in evidencia


def test_una_respuesta_lenta_falla():
    ok, evidencia = e.evaluar(e.PASOS[2], 200, "en camino", e.TOPE_DE_RESPUESTA + 1)
    assert not ok
    assert "tardo" in evidencia


def test_si_el_servicio_no_arranca_ningun_paso_pasa_en_vacio():
    resultados, _, _ = e.ensayar({"con_modelo": None, "sin_modelo": None})
    assert len(resultados) == len(e.PASOS)
    assert not any(ok for _, _, ok, _ in resultados)


def test_hablar_mas_de_la_cuenta_no_cabe():
    ok, _ = e.tiempo(habla=70, servicio=0.0)
    assert not ok
    ok, _ = e.tiempo(habla=40, servicio=0.0)
    assert ok


def test_el_teclado_cuenta_en_el_tiempo():
    _, evidencia = e.tiempo(habla=0, servicio=0.0)
    assert f"{len(e.PASOS) * e.SEGUNDOS_POR_PASO} s de teclado" in evidencia


def test_la_huella_del_respaldo_cambia_si_cambia_una_respuesta():
    a = [[200, "x"]] * len(e.PASOS)
    b = [[200, "y"]] + a[1:]
    assert e.huella(a) != e.huella(b)
    assert e.huella(a) in e.documento(a)
