"""Comprueba que una respuesta se apoya en los fragmentos recuperados.

Son reglas mecanicas: ven cifras en digitos, nombres de documento, citas [n] que no
existen y respuestas sin ninguna cita. No ven una afirmacion agregada sin cifras ni una
cifra escrita con letras (ver docs/registro_alucinaciones.md).

No importa nada del servicio, para que se pueda probar sola.
"""

import re

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(r"[\w\-]+\.(?:pdf|docx?|txt|md)", re.I)
CITAS = re.compile(r"\[(\d+)\]")


def problemas_de_respaldo(respuesta, fragmentos, sin_informacion, exigir_citas=False):
    """Devuelve (codigo, detalle) por problema; vacia si la respuesta cuadra.

    `fragmentos` es una lista de {"fuente": ..., "texto": ...}, en el orden en que el
    modelo los vio (la cita [1] es el primero). Con `exigir_citas=True` una respuesta que
    no cita ningun fragmento cuenta como sin respaldo: es lo que usa el servicio, cuyo
    prompt le pide al modelo citar cada afirmacion.
    """
    problemas = []
    if not fragmentos and respuesta != sin_informacion:
        problemas.append(("sin_respaldo", "responde sin ningun fragmento"))
    citadas = list(dict.fromkeys(CITAS.findall(respuesta)))
    if fragmentos and exigir_citas and respuesta != sin_informacion and not citadas:
        problemas.append(("sin_respaldo", "no cita ningun fragmento"))

    # Las cifras se buscan sin los nombres de documento ni las marcas de cita: el "2024"
    # de "tarifas_2024.pdf" o el "1" de "[1]" no son cifras que el modelo afirme.
    apoyo = " ".join(f["texto"] for f in fragmentos)
    cifras_apoyo = set(CIFRAS.findall(apoyo))
    sin_marcas = CITAS.sub("", DOCUMENTOS.sub("", respuesta))
    for cifra in dict.fromkeys(CIFRAS.findall(sin_marcas)):
        if cifra not in cifras_apoyo:
            problemas.append(("cifra_inventada", f"{cifra} no esta en el apoyo"))

    fuentes = {f["fuente"] for f in fragmentos}
    for nombre in dict.fromkeys(DOCUMENTOS.findall(respuesta)):
        if nombre not in fuentes:
            problemas.append(("fuente_inventada", f"{nombre} no se recupero"))
    for numero in citadas:
        if not 1 <= int(numero) <= len(fragmentos):
            problemas.append(("fuente_inventada", f"la cita [{numero}] no existe"))
    return problemas
