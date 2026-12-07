"""Genera docs/registro_ejecucion.md con la evidencia de una corrida.

Uso:
    python registrar_ejecucion.py

Escribe solo la zona automatica (entre AUTO:INICIO y AUTO:FIN).
Lo que escribas fuera de esa zona se conserva.
"""

import datetime
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

import httpx2

import ejecutar_escenarios as ee
from buscar_secretos import ASIGNACION, CLAVE_GOOGLE

REGISTRO = Path("docs/registro_ejecucion.md")
BITACORA = Path("docs/bitacora_ajustes.md")
INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"

# Lo declaras tu. Cada pieza es "real", "simulado" o "respaldo".
# Recuperacion y Modelo no se declaran aqui: se las pregunta a la API (modo_activo).
COMPONENTES = [
    ("Interfaz web", "real", "contenedor asistente-gas/interfaz"),
    ("API", "real", "contenedor asistente-gas/api"),
    ("Datos de pedidos", "simulado", "PEDIDOS en src/agente_con_herramientas.py"),
]

DETALLE_RECUPERACION = {
    "simulado": "EmbeddingsLexicos locales (vectorstore_sim), sin red",
    "real": "embeddings de Gemini (vectorstore)",
}
DETALLE_MODELO = {
    "simulado": "ModeloSimulado, sin red ni clave",
    "real": "modelo de Gemini",
}

PARTE_MANUAL = """## Qué se observó

[COMPLETAR] Lo que viste al ejecutar y que las cifras no dicen.

## Qué no se probó

[COMPLETAR] Lo que esta ejecución no demuestra, en una o dos frases.

## Siguiente paso

[COMPLETAR] Una sola acción concreta para la próxima iteración.
"""


def comando(*args):
    r = subprocess.run(
        args, capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    return r.returncode, (r.stdout + r.stderr).strip()


def commit_del_codigo():
    codigo, hash_corto = comando("git", "rev-parse", "--short", "HEAD")
    if codigo != 0:
        return "sin repositorio git"
    _, cambios = comando("git", "status", "--porcelain", "--", ".", f":!{REGISTRO}")
    estado = "con cambios sin confirmar" if cambios else "sin cambios"
    return f"{hash_corto} ({estado})"


def imagenes():
    _, texto = comando("docker", "compose", "ps", "--format", "json")
    filas = [json.loads(ln) for ln in texto.splitlines() if ln.startswith("{")]
    def nombre(f):
        # Si Docker devuelve el id de la imagen en vez de su etiqueta, se anota el servicio.
        return f["Service"] if f["Image"].startswith("sha256:") else f["Image"]

    return ", ".join(f"{nombre(f)} ({f['Health'] or f['State']})" for f in filas)


def pruebas():
    # Solo tests/: prompts/test_consistencia.py llama al proveedor real y no es de la solucion.
    _, texto = comando(sys.executable, "-m", "pytest", "-q", "tests")
    pasan = re.search(r"(\d+) passed", texto)
    fallan = re.search(r"(\d+) failed", texto)
    return (
        int(pasan.group(1)) if pasan else 0,
        int(fallan.group(1)) if fallan else 0,
    )


def iteraciones():
    if not BITACORA.exists():
        return 0, 0
    filas = [
        ln
        for ln in BITACORA.read_text(encoding="utf-8").splitlines()
        if ln.startswith("| ") and ln[2].isdigit()
    ]
    conservadas = sum(1 for ln in filas if "| conservar |" in ln)
    return len(filas), conservadas


def modo_activo():
    """Pregunta a la API en que modo corre: no lo declara el script."""
    try:
        datos = httpx2.get(ee.DESTINOS["api"] + "/salud", timeout=5).json()
    except (httpx2.HTTPError, ValueError):
        return "desconocido"
    return datos.get("modo", "desconocido")


def zona_automatica():
    resultados = ee.correr("interfaz")
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    pasan, fallan = pruebas()
    hechas, conservadas = iteraciones()
    ahora = datetime.datetime.now(datetime.timezone.utc)
    modo = modo_activo()
    filas = COMPONENTES + [
        ("Recuperación", modo, DETALLE_RECUPERACION.get(modo, "no se pudo consultar")),
        ("Modelo", modo, DETALLE_MODELO.get(modo, "no se pudo consultar")),
    ]
    lineas = [
        "## Ejecución",
        "",
        "| Campo | Valor |",
        "|---|---|",
        f"| Fecha (UTC) | {ahora:%Y-%m-%d %H:%M:%S} |",
        f"| Commit del código | {commit_del_codigo()} |",
        f"| Python | {platform.python_version()} |",
        f"| Imágenes | {imagenes()} |",
        "",
        "## Componentes",
        "",
        "| Componente | Modo | Detalle |",
        "|---|---|---|",
    ]
    lineas += [f"| {c} | {m} | {d} |" for c, m, d in filas]
    lineas += [
        "",
        "## Resultados",
        "",
        f"- Escenarios: {cumplidos} de {len(resultados)} cumplidos (por la interfaz).",
        f"- Pruebas automáticas: {pasan} pasan, {fallan} fallan.",
        f"- Ajustes: {hechas} iteraciones, {conservadas} conservadas "
        "(ver docs/bitacora_ajustes.md).",
        "",
        "| Escenario | Categoría | Resultado |",
        "|---|---|---|",
    ]
    for r in resultados:
        veredicto = "pasa" if not r["motivos"] else "; ".join(r["motivos"])
        lineas.append(f"| {r['id']} | {r['categoria']} | {veredicto.replace('|', '/')} |")
    return "\n".join(lineas)


def con_forma_de_secreto(texto):
    return bool(CLAVE_GOOGLE.search(texto) or ASIGNACION.search(texto))


def armar(zona, previo):
    if previo and INICIO in previo and FIN in previo:
        antes, _, resto = previo.partition(INICIO)
        _, _, despues = resto.partition(FIN)
        return f"{antes}{INICIO}\n{zona}\n{FIN}{despues}"
    return f"# Registro de ejecución\n\n{INICIO}\n{zona}\n{FIN}\n\n{PARTE_MANUAL}"


def main():
    try:
        httpx2.get(ee.DESTINOS["interfaz"] + "/salud", timeout=5)
        httpx2.get(ee.DESTINOS["api"] + "/salud", timeout=5)
    except httpx2.HTTPError:
        print("La solución no responde: ejecuta docker compose up -d --wait")
        return 1
    zona = zona_automatica()
    previo = REGISTRO.read_text(encoding="utf-8") if REGISTRO.exists() else ""
    texto = armar(zona, previo)
    if con_forma_de_secreto(texto):
        print("El registro tiene forma de secreto: no se escribio.")
        return 1
    REGISTRO.write_text(texto, encoding="utf-8")
    print(f"Registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
