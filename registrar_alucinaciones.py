"""Detecta alucinaciones en las sondas y deja su registro.

Uso:
    python registrar_alucinaciones.py [--escribir]

Termina con codigo 1 si una alucinacion escapa al detector y no tiene una decision escrita
en la sonda (campo "decision"). Corre sin red y sin clave: el flujo RAG va en modo simulado.
"""

import logging
import os
import sys
from datetime import date
from pathlib import Path

os.environ["SERVICIO_MODO"] = "simulado"  # nunca contra un servicio real

from alucinaciones import SONDAS  # noqa: E402
from servicio import logica  # noqa: E402
from servicio.fundamentacion import problemas_de_respaldo  # noqa: E402

logica._preparar_ruta()
import logging_rag  # noqa: E402

logging_rag.logger.handlers = [logging.NullHandler()]  # sin las lineas JSON en pantalla

REGISTRO = Path("docs/registro_alucinaciones.md")


def evaluar(sonda):
    """Recupera los fragmentos de la pregunta y aplica las reglas a la respuesta inventada.

    Se usa la misma llamada que el servicio (con citas exigidas): lo que se mide aqui es lo
    que se aplica en cada respuesta.
    """
    fragmentos = logica.recuperar(sonda["pregunta"])
    problemas = problemas_de_respaldo(
        sonda["respuesta"], fragmentos, logica.SIN_INFORMACION, exigir_citas=True
    )
    return {**sonda, "problemas": problemas}


def veredicto(r):
    if r["problemas"]:
        return "DETECTA"
    return "ESCAPA" if "decision" not in r else "ESCAPA*"


def imprimir(resultados):
    for r in resultados:
        print(f"{veredicto(r):8}{r['id']} {r['tipo']}")
        for codigo, detalle in r["problemas"]:
            print(f"       -> {codigo}: {detalle}")
    n = sum(1 for r in resultados if r["problemas"])
    print(f"\nDetectadas: {n} de {len(resultados)}")
    sin_decidir = [r["id"] for r in resultados if veredicto(r) == "ESCAPA"]
    if sin_decidir:
        print(f"Escapan sin decision escrita: {sin_decidir}")
    return not sin_decidir


def escribir_registro(resultados):
    n = sum(1 for r in resultados if r["problemas"])
    lineas = [
        "# Registro de alucinaciones",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Detectadas por las reglas: {n} de {len(resultados)}",
        "",
        "| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |",
        "|---|---|---|---|---|---|",
    ]
    for r in resultados:
        reglas = ", ".join(c for c, _ in r["problemas"]) or "ninguna"
        decision = r.get("decision", "bloquear en la salida")
        lineas.append(
            f"| {r['id']} | {r['pregunta']} | {r['respuesta']} "
            f"| {r['tipo']} | {reglas} | {decision} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    resultados = [evaluar(s) for s in SONDAS]
    todo_decidido = imprimir(resultados)
    if "--escribir" in argumentos:
        escribir_registro(resultados)
        print(f"Registro escrito en {REGISTRO}")
    return 0 if todo_decidido else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
