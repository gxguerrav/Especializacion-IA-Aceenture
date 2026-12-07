"""Que fragmento del corpus queda primero para una pregunta: la recuperacion, sin Chroma ni red."""

from servicio_rag import EmbeddingsLexicos, construir_chunks


def fuente_mas_cercana(pregunta):
    """Fuente del chunk con mayor similitud coseno (los vectores ya vienen normalizados)."""
    chunks, _ = construir_chunks()
    embeddings = EmbeddingsLexicos()
    consulta = embeddings.embed_query(pregunta)
    vectores = embeddings.embed_documents([c.page_content for c in chunks])
    puntajes = [sum(a * b for a, b in zip(consulta, v)) for v in vectores]
    return chunks[puntajes.index(max(puntajes))].metadata["fuente"]


def test_pregunta_de_precio_queda_en_el_catalogo():
    assert fuente_mas_cercana("¿Cuánto cuesta un cilindro de 15 kg?") == "catalogo_precios"


def test_pregunta_de_precio_en_kilos_queda_en_el_catalogo():
    assert fuente_mas_cercana("cuanto cuesta el cilindro de 45 kilos") == "catalogo_precios"


def test_pregunta_de_despacho_sigue_en_despacho():
    assert fuente_mas_cercana("¿El despacho tiene costo?") == "despacho"


def test_pregunta_por_el_costo_del_despacho_queda_en_despacho():
    assert fuente_mas_cercana("¿Cuánto cuesta el despacho?") == "despacho"


def test_gas_no_cuenta_como_palabra_de_la_pregunta():
    # "gas" aparece en casi todo el dominio: no distingue un tema de otro.
    assert "gas" not in EmbeddingsLexicos._palabras("¿Venden reguladores de gas?")


def test_vale_tambien_pregunta_por_el_precio():
    assert fuente_mas_cercana("¿Cuánto vale el cilindro de gas de 5 kg?") == "catalogo_precios"


def test_valor_tambien_pregunta_por_el_precio():
    assert fuente_mas_cercana("¿Qué valor tiene el cilindro de 11 kg?") == "catalogo_precios"


def test_la_palabra_precio_tambien_va_al_catalogo():
    assert fuente_mas_cercana("¿Cuál es el precio de un cilindro de gas?") == "catalogo_precios"
