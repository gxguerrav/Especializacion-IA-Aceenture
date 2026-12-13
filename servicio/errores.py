"""Un único formato de error para toda la API: {codigo, mensaje, campos?}.

No se repite el valor recibido (RNF-02) ni el mensaje de las excepciones internas.
"""

import logging

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("servicio")

CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido"}


class ModeloNoDisponible(Exception):
    """Se pidio el modelo real y no se puede usar (por ejemplo, falta la clave)."""


def error(estado, codigo, mensaje, **extra):
    contenido = {"codigo": codigo, "mensaje": mensaje, **extra}
    return JSONResponse(status_code=estado, content=contenido)


async def entrada_invalida(request, exc):
    campos = []
    for e in exc.errors():
        partes = [p for p in e["loc"][1:] if isinstance(p, str)]
        campos.append({"campo": ".".join(partes) or "cuerpo", "problema": e["msg"]})
    return error(
        422,
        "entrada_invalida",
        "La peticion no cumple el formato esperado.",
        campos=campos,
    )


async def error_http(request, exc):
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return error(exc.status_code, codigo, str(exc.detail))


async def modelo_no_disponible(request, exc):
    """503 a la vista: no se contesta con otro modelo sin avisar."""
    return error(503, "modelo_no_disponible", str(exc))


async def error_interno(request, exc):
    logger.error(
        "error interno en %s %s: %s",
        request.method,
        request.url.path,
        type(exc).__name__,
    )
    return error(500, "error_interno", "Ocurrio un error inesperado.")


def registrar(app):
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(ModeloNoDisponible, modelo_no_disponible)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(Exception, error_interno)
