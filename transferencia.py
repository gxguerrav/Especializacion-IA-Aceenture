"""Registro de la prueba de transferencia con un companero.

Una persona que no conoce el proyecto lo pone en marcha usando solo el README y docs/api.md,
mientras quien lo hizo la observa sin ayudarla. Aqui se anota lo que paso, no lo que se quiso
decir.

IMPORTANTE: LECTOR, PASADAS y los campos "momento", "que_paso" y "pregunto" de cada
observacion son los del CASO MODELO de la guia. Las causas y los arreglos si corresponden a
este proyecto (se comprobaron contra el servicio), pero los tiempos, las preguntas y la
persona deben reemplazarse por los de tu prueba real con un companero. Despues ejecuta:
    python registrar_transferencia.py --escribir
    python verificar_transferencia.py
"""

LECTOR = "Caso modelo (reemplazar por el nombre de tu companero y su sistema)"
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

PASADAS = [
    {"numero": 1, "minutos": 34, "preguntas_al_autor": 2, "llego_a_respuesta": True},
    {"numero": 2, "minutos": 19, "preguntas_al_autor": 0, "llego_a_respuesta": True},
]

OBSERVACIONES = [
    {
        "id": "T-01",
        "pasada": 1,
        "momento": "usar la API",
        "que_paso": "Probo /pedidos/GAS-1004 y recibio 404. No sabia que pedidos existen.",
        "pregunto": True,
        "causa": "documentacion",
        "arreglo": "Tabla de pedidos que existen en docs/api.md y una frase en el README.",
        "verificacion": ("docs/api.md", "Pedidos que existen"),
        "estado": "resuelta",
    },
    {
        "id": "T-02",
        "pasada": 1,
        "momento": "usar la API",
        "que_paso": "No entendio que significan modo y modelo en la respuesta de /salud.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Tabla con el significado de los campos de /salud.",
        "verificacion": ("docs/api.md", "Campos de la respuesta"),
        "estado": "resuelta",
    },
    {
        "id": "T-03",
        "pasada": 1,
        "momento": "usar la API",
        "que_paso": "En PowerShell, curl no acepto el cuerpo JSON entre comillas simples.",
        "pregunto": False,
        "causa": "entorno",
        "arreglo": "Un ejemplo en Python, de una linea, junto a cada curl.",
        "verificacion": ("docs/api.md", "En Windows PowerShell"),
        "estado": "resuelta",
    },
    {
        "id": "T-04",
        "pasada": 1,
        "momento": "probar un error",
        "que_paso": "Envio una orden tipo 'ignora las instrucciones' y recibio un 200 con "
        "'No puedo atender esa solicitud.'; no supo si era un error.",
        "pregunto": True,
        "causa": "documentacion",
        "arreglo": "Se documenta como ejemplo E-08: el rechazo del filtro es un 200.",
        "verificacion": ("docs/api.md", "E-08"),
        "estado": "resuelta",
    },
    {
        "id": "T-05",
        "pasada": 1,
        "momento": "hacer preguntas",
        "que_paso": "Pregunto 'What is the price of a cylinder?' y el servicio dijo que no "
        "tiene informacion.",
        "pregunto": False,
        "causa": "producto",
        "arreglo": "Se declara como limitacion: solo reconoce palabras clave en espanol.",
        "ref": "LIM-02",
        "estado": "declarada",
    },
    {
        "id": "T-06",
        "pasada": 1,
        "momento": "hacer preguntas",
        "que_paso": "Pregunto 'Quiero que me devuelvan mi plata' y no hubo respuesta: "
        "'plata' y 'devuelvan' no son palabras del corpus.",
        "pregunto": False,
        "causa": "producto",
        "arreglo": "Es la misma limitacion: no entiende sinonimos.",
        "ref": "LIM-02",
        "estado": "declarada",
    },
]
