"""Genera docs/api.md ejecutando cada ejemplo contra la aplicacion.

Uso:
    python generar_api_md.py              # escribe docs/api.md
    python generar_api_md.py --comprobar  # falla si no esta al dia

Se ejecuta desde la raiz del repositorio.
"""

import contextlib
import json
import logging
import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS, SALUD_CAMPOS
from servicio import logica
from servicio.main import app

SALIDA = Path("docs/api.md")
BASE = "http://127.0.0.1:8000"
CORRECTA = "Respuesta correcta."
# Entorno de referencia: el documento no debe depender del equipo de quien lo genera.
ENTORNO_BASE = {"ENTORNO": "desarrollo", "SERVICIO_MODO": "simulado"}


@contextlib.contextmanager
def con_entorno(entorno):
    """Fija variables de entorno y las restaura al salir."""
    antes = {n: os.environ.get(n) for n in entorno}
    for nombre, valor in entorno.items():
        if valor is None:
            os.environ.pop(nombre, None)
        else:
            os.environ[nombre] = valor
    try:
        yield
    finally:
        for nombre, valor in antes.items():
            if valor is None:
                os.environ.pop(nombre, None)
            else:
                os.environ[nombre] = valor


def regla(esquema):
    """Resume las restricciones de un campo en una frase corta."""
    partes = []
    if "minLength" in esquema and "maxLength" in esquema:
        minimo, maximo = esquema["minLength"], esquema["maxLength"]
        partes.append(f"{minimo} a {maximo} caracteres")
    if "pattern" in esquema:
        partes.append(f"formato `{esquema['pattern']}`")
    return ", ".join(partes) or "sin restriccion"


def esquema_de(spec, ref):
    return spec["components"]["schemas"][ref.rsplit("/", 1)[1]]


def curl(ej):
    orden = f"curl -s {BASE}{ej['ruta']}"
    if "json" in ej:
        cuerpo = json.dumps(ej["json"], ensure_ascii=False)
        orden = (
            f"curl -s -X {ej['metodo']} {BASE}{ej['ruta']} \\\n"
            '  -H "Content-Type: application/json" \\\n'
            f"  -d '{cuerpo}'"
        )
    return orden


def condicion(ej):
    """Frase que dice con que variables se obtiene el ejemplo."""
    partes = [
        f"sin `{n}`" if v is None else f"con `{n}={v}`"
        for n, v in ej.get("entorno", {}).items()
    ]
    if not partes:
        return None
    return f"Se obtiene arrancando el servicio {' y '.join(partes)}."


def python_de(ej):
    """El mismo ejemplo como una linea de Python (funciona en PowerShell)."""
    url = f"{BASE}{ej['ruta']}"
    if "json" in ej:
        llamada = f"httpx2.post('{url}', json={ej['json']!r})"
    else:
        llamada = f"httpx2.get('{url}')"
    return f'python -c "import httpx2; r = {llamada}; print(r.status_code, r.json())"'


def ejecutar(cliente, ej):
    with con_entorno({**ENTORNO_BASE, **ej.get("entorno", {})}):
        r = cliente.request(ej["metodo"], ej["ruta"], json=ej.get("json"))
    return r.status_code, r.json()


def ruta_de(ejemplo_ruta):
    """/pedidos/GAS-1001 se documenta bajo /pedidos/{pedido_id}."""
    if ejemplo_ruta.startswith("/pedidos/"):
        return "/pedidos/{pedido_id}"
    return ejemplo_ruta


def seccion_ejemplo(cliente, ej):
    estado, cuerpo = ejecutar(cliente, ej)
    texto = json.dumps(cuerpo, ensure_ascii=False, indent=2)
    lineas = [f"#### {ej['id']}. {ej['titulo']}", ""]
    frase = condicion(ej)
    if frase:
        lineas += [frase, ""]
    lineas += [
        "```",
        curl(ej),
        "```",
        "",
        "En Windows PowerShell, o si prefieres Python:",
        "",
        "```",
        python_de(ej),
        "```",
        "",
        f"Respuesta: estado **{estado}**.",
        "",
        "```json",
        texto,
        "```",
        "",
    ]
    return lineas


def datos_extra(ruta):
    """Tablas que el contrato no tiene y quien usa la API necesita."""
    if ruta == "/salud":
        lineas = ["**Campos de la respuesta**", ""]
        lineas += ["| Campo | Significado |", "|-------|-------------|"]
        for nombre, texto in SALUD_CAMPOS.items():
            lineas.append(f"| `{nombre}` | {texto} |")
        return lineas + [""]
    if ruta.startswith("/pedidos/"):
        # Salen de los datos del servicio, no de una lista escrita aparte.
        logica._preparar_ruta()
        from agente_con_herramientas import PEDIDOS

        lineas = ["**Pedidos que existen (datos simulados)**", ""]
        lineas += ["| Pedido | Estado |", "|--------|--------|"]
        for pedido in PEDIDOS:
            lineas.append(f"| `{pedido}` | {logica.estado_pedido(pedido)} |")
        return lineas + ["", "Cualquier otro pedido da 404.", ""]
    return []


def seccion_operacion(cliente, spec, metodo, ruta, op):
    lineas = [f"## {metodo.upper()} {ruta}", "", op["summary"] + ".", ""]
    if op.get("description"):
        lineas += [op["description"], ""]
    for p in op.get("parameters", []):
        lineas += [
            "**Parametro de ruta**",
            "",
            "| Nombre | Regla | Descripcion |",
            "|--------|-------|-------------|",
            f"| `{p['name']}` | {regla(p['schema'])} | {p['description']} |",
            "",
        ]
    if "requestBody" in op:
        ref = op["requestBody"]["content"]["application/json"]
        campos = esquema_de(spec, ref["schema"]["$ref"])["properties"]
        lineas += [
            "**Cuerpo (JSON)**",
            "",
            "| Campo | Regla | Descripcion |",
            "|-------|-------|-------------|",
        ]
        for nombre, e in campos.items():
            lineas.append(f"| `{nombre}` | {regla(e)} | {e['description']} |")
        lineas.append("")
    lineas += ["**Respuestas**", "", "| Estado | Significado |"]
    lineas.append("|--------|-------------|")
    for codigo, r in op["responses"].items():
        texto = CORRECTA if codigo == "200" else r["description"]
        lineas.append(f"| {codigo} | {texto} |")
    lineas.append("")
    lineas += datos_extra(ruta)
    lineas += ["**Ejemplos**", ""]
    for ej in EJEMPLOS:
        if ej["metodo"] == metodo.upper() and ruta_de(ej["ruta"]) == ruta:
            lineas += seccion_ejemplo(cliente, ej)
    return lineas


def seccion_errores(spec):
    campos = esquema_de(spec, "#/components/schemas/ErrorRespuesta")
    lineas = [
        "## Formato de los errores",
        "",
        "Todos los errores tienen la misma forma:",
        "",
        "| Campo | Descripcion |",
        "|-------|-------------|",
    ]
    for nombre, e in campos["properties"].items():
        lineas.append(f"| `{nombre}` | {e['description']} |")
    return lineas + [""]


def sin_ejemplos(spec):
    """Operaciones del servicio que ningun ejemplo ilustra."""
    cubiertas = {(ej["metodo"], ruta_de(ej["ruta"])) for ej in EJEMPLOS}
    return [
        f"{metodo.upper()} {ruta}"
        for ruta, metodos in spec["paths"].items()
        for metodo in metodos
        if (metodo.upper(), ruta) not in cubiertas
    ]


def documento():
    cliente = TestClient(app, raise_server_exceptions=False)
    spec = app.openapi()
    lineas = [
        "# Referencia de la API",
        "",
        "Generado por `generar_api_md.py`: cada respuesta es la que el servicio devuelve. "
        "No se edita a mano.",
        "",
        f"Direccion base: {BASE}",
        "",
    ]
    for ruta, metodos in spec["paths"].items():
        for metodo, op in metodos.items():
            lineas += seccion_operacion(cliente, spec, metodo, ruta, op)
    lineas += seccion_errores(spec)
    return "\n".join(lineas)


def main(argumentos):
    faltan = sin_ejemplos(app.openapi())
    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1
    logging.disable(logging.CRITICAL)  # el flujo RAG imprime sus registros; aqui estorban
    try:
        texto = documento()
    finally:
        logging.disable(logging.NOTSET)
    if "--comprobar" in argumentos:
        actual = SALIDA.read_text(encoding="utf-8")
        if actual != texto:
            print(f"{SALIDA} esta desactualizado: ejecuta python generar_api_md.py")
            return 1
        print(f"{SALIDA} esta al dia con el servicio")
        return 0
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"escrito {SALIDA}: {len(EJEMPLOS)} ejemplos ejecutados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
