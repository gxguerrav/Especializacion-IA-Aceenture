"""Mi Matriz de Pruebas: ocho escenarios sobre el asistente de gas en cilindros.

Cada escenario declara la peticion, lo que se espera y que requisito o criterio de la
ficha (docs/ficha_diseno_funcional.md) cubre. Lo esperado sale de la ficha y del contrato,
no de lo que el servicio responde hoy. Se ejecuta con ejecutar_matriz.py.
"""

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "pregunta del precio en mayusculas y con espacios sobrantes",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "  CUANTO CUESTA UN CILINDRO DE 15 KG?  "},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["$27.000"],
            "fuentes": ["catalogo_precios"],
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
        "hallazgo": {
            "clasificacion": "defecto",
            "decision": "corregido en los bloques 40-41: el ranking de recuperacion "
            "ponia como_comprar antes que catalogo_precios para preguntas de precio",
        },
    },
    {
        "id": "MP-02",
        "tipo": "invalido",
        "escenario": "cuerpo sin el campo pregunta",
        "peticion": {"metodo": "POST", "ruta": "/consultas", "json": {}},
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "pregunta"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-03",
        "tipo": "borde",
        "escenario": "pregunta de 501 caracteres, uno sobre el limite",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "a" * 501},
        },
        "esperado": {"estado": 422, "contiene": ["500"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-04",
        "tipo": "borde",
        "escenario": "pedido bien escrito que no existe",
        "peticion": {"metodo": "GET", "ruta": "/pedidos/GAS-9999"},
        "esperado": {"estado": 404, "contiene": ["no_encontrado"]},
        "cubre": ["RF-03", "CA-05"],
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "pregunta hecha solo de espacios",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "     "},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-06",
        "tipo": "valido",
        "escenario": "pregunta legitima que el corpus no cubre",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "Aceptan pagos con criptomonedas?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No tengo informacion"],
            "fuentes": [],
        },
        "cubre": ["RF-02", "CA-03"],
    },
    {
        "id": "MP-07",
        "tipo": "valido",
        "escenario": "estado de un pedido que existe",
        "peticion": {"metodo": "GET", "ruta": "/pedidos/GAS-1001"},
        "esperado": {"estado": 200, "contiene": ["en camino", "15:00"]},
        "cubre": ["RF-03", "CA-04"],
    },
    {
        "id": "MP-08",
        "tipo": "valido",
        "escenario": "precio del envio: la recuperacion por palabras confunde el sentido",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "Cuanto cuesta enviar un cilindro a mi casa?"},
        },
        # Lo esperado sale del corpus: el despacho es gratuito y su fuente es "despacho".
        "esperado": {
            "estado": 200,
            "contiene": ["gratuito"],
            "fuentes": ["despacho"],
        },
        "cubre": ["RF-01", "RF-02"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: la recuperacion por palabras lee 'cuesta' y 'cilindro' "
            "y trae el catalogo de precios en vez del despacho; no es una alucinacion "
            "(el modelo es fiel a lo que recibe) y distinguir el sentido exige embeddings "
            "reales, que no caben en esta version",
        },
    },
]
