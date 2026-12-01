"""Contrato del servicio: qué entra y qué sale de cada endpoint (ficha: RF-01, RF-02, RF-03)."""

from pydantic import BaseModel, ConfigDict, Field


class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        min_length=3,
        max_length=500,
        description="Pregunta del usuario en lenguaje natural, entre 3 y 500 caracteres.",
        examples=["¿Cuánto cuesta un cilindro de 15 kg?"],
    )


class Respuesta(BaseModel):
    respuesta: str = Field(description="Texto de la respuesta.")
    fuentes: list[str] = Field(
        description="Documentos que respaldan la respuesta; vacía si no hay información."
    )


class EstadoPedido(BaseModel):
    pedido_id: str = Field(description="Número del pedido consultado, por ejemplo GAS-1001.")
    estado: str = Field(
        description="Estado del pedido según los datos simulados."
    )


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla.")
    problema: str = Field(description="Que regla incumple.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Codigo estable del error.")
    mensaje: str = Field(description="Explicacion legible del error.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Detalle por campo, si aplica."
    )
