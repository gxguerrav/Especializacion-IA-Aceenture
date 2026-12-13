"""Pruebas del medidor del guion de la defensa."""

import re

import medir_guion as m

TEXTO = m.GUION.read_text(encoding="utf-8")
DICE = int(re.search(r"(\d+)\s+pruebas", TEXTO).group(1))


def test_el_guion_del_proyecto_cumple_las_reglas_baratas():
    for regla in (
        m.secciones_y_tiempo,
        m.palabras_por_seccion,
        m.identificadores,
        m.riesgos_mayores,
        m.diapositivas,
        m.demo_coincide,
        m.pendientes_y_secretos,
    ):
        ok, evidencia = regla(TEXTO)
        assert ok, evidencia


def test_una_seccion_que_no_cabe_en_su_tiempo_falla():
    largo = TEXTO.replace(
        "## 2. Arquitectura", "Otra frase de relleno. " * 12 + "\n\n## 2. Arquitectura"
    )
    ok, evidencia = m.palabras_por_seccion(largo)
    assert not ok
    assert "problema" in evidencia


def test_un_tiempo_que_no_suma_ocho_falla():
    ok, evidencia = m.secciones_y_tiempo(
        TEXTO.replace("## 2. Arquitectura (2 min)", "## 2. Arquitectura (3 min)")
    )
    assert not ok
    assert "9" in evidencia


def test_un_identificador_inexistente_falla():
    ok, evidencia = m.identificadores(TEXTO.replace("D-06", "D-99", 1))
    assert not ok
    assert "D-99" in evidencia


def test_un_guion_que_no_nombra_los_riesgos_mayores_falla():
    sin = TEXTO.replace("R-06", "R-02")
    ok, evidencia = m.riesgos_mayores(sin)
    assert not ok
    assert "R-06" in evidencia


def test_gas_1001_no_se_confunde_con_un_identificador():
    assert m.citados("El pedido GAS-1001 y la decision D-03.") == {"D-03"}


def test_la_palabra_todo_en_espanol_no_es_un_pendiente():
    ok, _ = m.pendientes_y_secretos("Todo reembolso pasa por una persona.")
    assert ok
    ok, _ = m.pendientes_y_secretos("Falta esto: [COMPLETAR] y TODO revisar.")
    assert not ok


def test_una_tecnologia_que_no_esta_en_el_proyecto_falla():
    ok, evidencia = m.tecnologias(TEXTO + " Usamos Redis.")
    assert not ok
    assert "Redis" in evidencia


def test_una_cifra_vieja_falla(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE + 1)
    ok, evidencia = m.cifras(TEXTO)
    assert not ok
    assert f"dice {DICE} pruebas y hay {DICE + 1}" in evidencia


def test_las_cifras_vigentes_pasan(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE)
    ok, evidencia = m.cifras(TEXTO)
    assert ok, evidencia


def test_un_guion_sin_cifras_no_pasa_en_vacio():
    ok, _ = m.cifras("Un guion sin numeros.")
    assert not ok


def test_un_paso_de_la_demo_que_no_coincide_falla():
    ok, evidencia = m.demo_coincide(
        TEXTO.replace("PASO-3 El estado de un pedido", "PASO-3 Otra cosa")
    )
    assert not ok
    assert "PASO-3" in evidencia


def test_un_paso_de_menos_en_el_guion_falla():
    ok, evidencia = m.demo_coincide(
        TEXTO.replace("- PASO-7 Una falla honesta sin modelo\n", "")
    )
    assert not ok
    assert "6 pasos" in evidencia


def test_un_guion_sin_pasos_de_demo_falla():
    ok, _ = m.demo_coincide("## 4. Demo (2 min)\nsin lista\n")
    assert not ok
