"""Busca secretos donde no deben estar: archivos del repositorio, git, .env.example e imagen.

Cinco comprobaciones (SEC-1 a SEC-5). Imprime los hallazgos con el valor parcialmente
oculto para no escribir la clave en la terminal.

Uso (desde la raíz del repositorio):
    python buscar_secretos.py                       # sin revisar la imagen
    python buscar_secretos.py asistente-gas/api:0.3 # revisa también la imagen
Es una red de seguridad: no detecta claves con otro formato o con un nombre que no
contenga KEY, TOKEN, SECRET o PASSWORD.
"""

import re
import subprocess
import sys
from pathlib import Path

CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")
NOMBRE = r"\b[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*"
NOMBRE_SECRETO = re.compile(NOMBRE)
# Asignación NOMBRE=valor o NOMBRE: valor (archivos de texto, YAML, Dockerfile, .env).
ASIGNACION = re.compile(rf"{NOMBRE}\s*[=:]\s*['\"]?([A-Za-z0-9][^\s'\"$]{{5,}})")
# En Python se exige el valor entre comillas, para no confundirlo con una variable.
ASIGNACION_PY = re.compile(rf"{NOMBRE}\s*=\s*['\"]([A-Za-z0-9][^\s'\"$]{{5,}})['\"]")

IGNORAR_EXTENSIONES = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".docx", ".xlsx", ".zip"}
IGNORAR_ARCHIVOS = {"buscar_secretos.py"}  # contiene los patrones, no secretos


def ocultar(valor):
    return valor[:3] + "***"


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout.strip()


def archivos():
    """Archivos que git sigue o que seguiría (no ignorados): excluye .env y cachés."""
    _, listado = git("ls-files", "--cached", "--others", "--exclude-standard")
    for nombre in listado.splitlines():
        ruta = Path(nombre)
        if (
            ruta.is_file()
            and ruta.suffix.lower() not in IGNORAR_EXTENSIONES
            and ruta.name not in IGNORAR_ARCHIVOS
        ):
            yield ruta


def buscar_en_archivos():
    hallazgos = []
    for ruta in archivos():
        texto = ruta.read_text(encoding="utf-8", errors="ignore")
        for n, linea in enumerate(texto.splitlines(), start=1):
            for m in CLAVE_GOOGLE.finditer(linea):
                hallazgos.append(f"{ruta}:{n} {ocultar(m.group())}")
            regla = ASIGNACION_PY if ruta.suffix == ".py" else ASIGNACION
            for m in regla.finditer(linea):
                hallazgos.append(f"{ruta}:{n} valor {ocultar(m.group(1))}")
    return hallazgos


def archivos_limpios():
    hallazgos = buscar_en_archivos()
    if hallazgos:
        return False, f"{len(hallazgos)} hallazgos: {hallazgos[:3]}"
    return True, "ningun valor con forma de secreto"


def env_ignorado():
    codigo, _ = git("check-ignore", "-q", ".env")
    return codigo == 0, ".env figura en .gitignore"


def env_no_versionado():
    _, listado = git("ls-files", ".env")
    return listado == "", "git no sigue el archivo .env"


def ejemplo_sin_valores():
    ruta = Path(".env.example")
    if not ruta.exists():
        return False, "no existe .env.example"
    con_valor = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.lstrip().startswith("#"):
            continue
        nombre, _, valor = linea.partition("=")
        if NOMBRE_SECRETO.search(nombre) and valor.strip().strip("\"'"):
            con_valor.append(nombre)
    if con_valor:
        return False, f"secretos con valor: {con_valor}"
    return True, ".env.example existe y no trae secretos"


def docker_salida(*args):
    r = subprocess.run(["docker", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout.strip()


def imagen_limpia():
    if len(sys.argv) < 2:
        return True, "sin imagen indicada: no se reviso"
    imagen = sys.argv[1]
    codigo, entorno = docker_salida(
        "image", "inspect", "-f", "{{range .Config.Env}}{{println .}}{{end}}", imagen
    )
    if codigo != 0:
        return False, f"no se pudo inspeccionar {imagen}"
    _, historial = docker_salida("history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen)
    sospechosos = []
    for linea in (entorno + "\n" + historial).splitlines():
        m = ASIGNACION.search(linea)
        if m:
            sospechosos.append(ocultar(m.group(1)))
    if sospechosos:
        return False, f"{imagen} guarda {len(sospechosos)} valores"
    return True, f"{imagen} no guarda valores de secretos"


COMPROBACIONES = [
    ("SEC-1", "archivos sin secretos", archivos_limpios),
    ("SEC-2", ".env ignorado por git", env_ignorado),
    ("SEC-3", ".env fuera del repositorio", env_no_versionado),
    ("SEC-4", ".env.example sin secretos", ejemplo_sin_valores),
    ("SEC-5", "imagen sin secretos", imagen_limpia),
]


def ejecutar():
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        ok, evidencia = prueba()
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
