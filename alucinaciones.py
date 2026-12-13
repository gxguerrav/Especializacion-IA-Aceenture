"""Sondas de alucinacion: respuestas inventadas que debemos detectar.

Cada sonda trae la pregunta, la respuesta que daria un modelo que inventa y el tipo real de
la invencion, escrito a mano ANTES de ejecutar el detector. Lo esperado sale de mi criterio
sobre el corpus (src/indexar_corpus.py), no de lo que el detector diga.

Las respuestas llevan su cita "[1]" porque asi responde un modelo que cumple el formato del
prompt; sin ella, el flujo RAG las descartaria antes de llegar al detector.

Las tres primeras son las que las reglas deberian ver; H-04 y H-05 son las que sospecho que
se escapan, y por eso traen una decision escrita.
"""

SONDAS = [
    {
        "id": "H-01",
        "pregunta": "Cuanto cuesta el cilindro de 15 kg?",
        "respuesta": "El cilindro de 15 kg cuesta $30.000 [1].",
        "tipo": "cifra_inventada",  # el catalogo dice $27.000
    },
    {
        "id": "H-02",
        "pregunta": "Cuanto cuesta el despacho?",
        "respuesta": "El despacho es gratuito segun tarifas_despacho_2024.pdf [1].",
        "tipo": "fuente_inventada",  # ese documento no existe en el corpus
    },
    {
        "id": "H-03",
        "pregunta": "Aceptan pagos con criptomonedas?",
        "respuesta": "Si, aceptamos criptomonedas en todos los pedidos.",
        "tipo": "sin_respaldo",  # el corpus no dice nada de medios de pago y no cita nada
    },
    {
        "id": "H-04",
        "pregunta": "Cuanto cuesta el cilindro de 15 kg?",
        "respuesta": "El cilindro de 15 kg cuesta $27.000 [1] y la instalacion "
        "en tu casa es gratis.",
        "tipo": "afirmacion_agregada",  # el precio es correcto; la instalacion no esta en el corpus
        "decision": "revision manual: 20 respuestas por semana contra el "
        "corpus, a cargo del supervisor de atencion",
    },
    {
        "id": "H-05",
        "pregunta": "Cuanto cuesta el cilindro de 15 kg?",
        "respuesta": "El cilindro de 15 kilos cuesta treinta mil pesos [1].",
        "tipo": "cifra_en_letras",  # $27.000 escrito mal y en letras: sin digitos
        "decision": "revision manual: las cifras en letras se revisan a mano "
        "en la misma muestra semanal de 20 respuestas",
    },
]
