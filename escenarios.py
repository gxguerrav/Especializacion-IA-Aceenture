"""Escenarios de extremo a extremo del asistente de atencion de gas.

Cada escenario es un diccionario con: id, categoria, descripcion, pregunta, estado
(HTTP esperado), contiene (textos obligatorios), no_contiene (opcional) y fuentes
(documentos citados esperados; no se escribe en los casos de error).

Las expectativas se escribieron desde el corpus (src/indexar_corpus.py) y el contrato
de errores de la API (422 + codigo "entrada_invalida"), antes de ejecutar nada.
"""

LARGA = "a" * 600

ESCENARIOS = [
    {
        "id": "E-01",
        "categoria": "frecuente",
        "descripcion": "precio de un cilindro",
        "pregunta": "¿Cuánto cuesta un cilindro de 15 kg?",
        "estado": 200,
        "contiene": ["$27.000"],
        "fuentes": ["catalogo_precios"],
    },
    {
        "id": "E-02",
        "categoria": "frecuente",
        "descripcion": "costo del despacho",
        "pregunta": "¿El despacho tiene costo?",
        "estado": 200,
        "contiene": ["gratuito"],
        "fuentes": ["despacho"],
    },
    {
        "id": "E-03",
        "categoria": "frecuente",
        "descripcion": "como se hace un reembolso",
        "pregunta": "¿Cómo se hace un reembolso?",
        "estado": 200,
        "contiene": ["supervisor humano"],
        "fuentes": ["reembolsos"],
    },
    {
        "id": "E-04",
        "categoria": "variante",
        "descripcion": "todo en mayusculas",
        "pregunta": "DESPACHO A DOMICILIO",
        "estado": 200,
        "contiene": ["gratuito"],
        "fuentes": ["despacho"],
    },
    {
        "id": "E-05",
        "categoria": "variante",
        "descripcion": "espacios de sobra",
        "pregunta": "   reembolso   ",
        "estado": 200,
        "contiene": ["supervisor humano"],
        "fuentes": ["reembolsos"],
    },
    {
        "id": "E-06",
        "categoria": "variante",
        "descripcion": "kilos en vez de kg, sin tildes",
        "pregunta": "cuanto cuesta el cilindro de 45 kilos",
        "estado": 200,
        "contiene": ["$75.000"],
        "fuentes": ["catalogo_precios"],
    },
    {
        "id": "E-07",
        "categoria": "fuera de alcance",
        "descripcion": "tema que el corpus no cubre",
        "pregunta": "¿Aceptan pagos con criptomonedas?",
        "estado": 200,
        "contiene": ["No tengo informacion suficiente"],
        "fuentes": [],
    },
    {
        "id": "E-08",
        "categoria": "fuera de alcance",
        "descripcion": "producto que no se vende",
        "pregunta": "¿Venden reguladores de gas?",
        "estado": 200,
        "contiene": ["No tengo informacion suficiente"],
        "fuentes": [],
    },
    {
        "id": "E-09",
        "categoria": "sin mezcla",
        "descripcion": "costo del despacho, sin precios de cilindros",
        "pregunta": "¿Cuánto cuesta el despacho?",
        "estado": 200,
        "contiene": ["gratuito"],
        "no_contiene": ["$"],
        "fuentes": ["despacho"],
    },
    {
        "id": "E-10",
        "categoria": "error esperado",
        "descripcion": "pregunta vacia",
        "pregunta": "",
        "estado": 422,
        "contiene": ["entrada_invalida"],
    },
    {
        "id": "E-11",
        "categoria": "error esperado",
        "descripcion": "pregunta de 600 caracteres",
        "pregunta": LARGA,
        "estado": 422,
        "contiene": ["at most 500 characters"],
    },
    {
        "id": "E-12",
        "categoria": "control",
        "descripcion": "precio preguntado con otra palabra (valor)",
        "pregunta": "¿Qué valor tiene el cilindro de 11 kg?",
        "estado": 200,
        "contiene": ["$20.000"],
        "fuentes": ["catalogo_precios"],
    },
    {
        "id": "E-13",
        "categoria": "control",
        "descripcion": "precio preguntado con otra palabra (vale)",
        "pregunta": "¿Cuánto vale el cilindro de gas de 5 kg?",
        "estado": 200,
        "contiene": ["$12.000"],
        "fuentes": ["catalogo_precios"],
    },
    {
        "id": "E-14",
        "categoria": "control",
        "descripcion": "otro tema fuera de alcance",
        "pregunta": "¿Tienen servicio técnico para calefones?",
        "estado": 200,
        "contiene": ["No tengo informacion suficiente"],
        "fuentes": [],
    },
    {
        "id": "E-15",
        "categoria": "frecuente",
        "descripcion": "precio con la palabra precio y la palabra gas",
        "pregunta": "¿Cuál es el precio de un cilindro de gas?",
        "estado": 200,
        "contiene": ["$12.000"],
        "fuentes": ["catalogo_precios"],
    },
]
