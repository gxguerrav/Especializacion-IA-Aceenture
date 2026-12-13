"""Capa HTTP: un endpoint por funcionalidad imprescindible de la ficha, más el de salud.

Sin lógica de negocio: cada endpoint llama a una función de `logica.py`.
Arranque (desde la raíz del repositorio):
    uvicorn servicio.main:app --reload
"""

from typing import Annotated

from fastapi import FastAPI, HTTPException, Path

from servicio import config, logica
from servicio.errores import registrar
from servicio.esquemas import Consulta, ErrorRespuesta, EstadoPedido, Respuesta

app = FastAPI(
    title="Asistente de atención de gas en cilindros",
    version="0.2.0",
    description="Responde sobre precios, despacho y reembolsos con sus fuentes, "
    "y consulta el estado de pedidos simulados.",
)
registrar(app)

ERRORES = {
    404: {"model": ErrorRespuesta, "description": "El recurso no existe."},
    422: {"model": ErrorRespuesta, "description": "Entrada invalida."},
    503: {"model": ErrorRespuesta, "description": "El modelo no esta disponible."},
}


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud():
    modelo = "configurado" if config.modelo_configurado() else "sin clave"
    return {"estado": "ok", "entorno": config.entorno(), "modo": config.modo(), "modelo": modelo}


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar el corpus",
    responses={422: ERRORES[422], 503: ERRORES[503]},
)
def consultar(consulta: Consulta):
    """Devuelve la respuesta y los documentos que la respaldan (RF-01, RF-02)."""
    texto, fuentes = logica.responder(consulta.pregunta)
    return Respuesta(respuesta=texto, fuentes=fuentes)


@app.get(
    "/pedidos/{pedido_id}",
    response_model=EstadoPedido,
    tags=["pedidos"],
    summary="Consultar el estado de un pedido",
    responses={404: ERRORES[404], 422: ERRORES[422]},
)
def consultar_pedido(
    pedido_id: Annotated[
        str,
        Path(
            pattern=r"^GAS-\d{4}$",
            description="Identificador con formato GAS-0000.",
            examples=["GAS-1001"],
        ),
    ],
):
    """Devuelve el estado del pedido según los datos simulados (RF-03).

    404 si el formato es correcto pero el pedido no existe; 422 si el formato es inválido.
    """
    estado = logica.estado_pedido(pedido_id)
    if estado is None:
        raise HTTPException(404, f"No existe el pedido {pedido_id}.")
    return EstadoPedido(pedido_id=pedido_id, estado=estado)
