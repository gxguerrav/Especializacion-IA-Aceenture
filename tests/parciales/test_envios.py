from servicio.logica import estado_pedido


def test_pedido_en_camino():
    assert estado_pedido("GAS-1001") == "en camino, llega hoy entre las 15:00 y las 18:00"


def test_pedido_entregado():
    assert estado_pedido("GAS-1002") == "entregado ayer"


def test_pedido_inexistente_devuelve_none():
    assert estado_pedido("GAS-9999") is None


def test_no_corrige_identificadores_mal_escritos():
    assert estado_pedido("gas-1001") is None


def test_contrato_el_estado_es_texto_o_none():
    for pedido in ("GAS-1001", "GAS-1002", "GAS-1003", "GAS-9999", ""):
        estado = estado_pedido(pedido)
        assert estado is None or isinstance(estado, str)
