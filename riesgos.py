"""Matriz de riesgos del asistente de gas en cilindros, con mitigaciones verificadas.

Cada riesgo trae su mitigacion, la evidencia que se puede ejecutar para comprobarla y el
riesgo que queda despues de mitigar. Parte de la matriz del Modulo 2 (src/matriz_riesgos.py)
y la pone al dia con lo que se descubrio en la unidad 3.5.

Puntaje = probabilidad x impacto (1 a 5). Cortes: >=15 CRITICO, >=9 ALTO, >=4 MEDIO, resto BAJO.
Criterio de los numeros (ya no se adivinan, se eligen con lo observado):
  probabilidad  5 ocurre con frecuencia | 4 lo vi fallar en mi bateria sin defensa
                3 plausible, sin verlo fallar | 2 requiere condiciones poco comunes | 1 no se espera
  impacto       5 datos personales, dinero o decisiones irreversibles
                4 respuestas incorrectas que alguien actua como ciertas
                3 informacion interna de la solucion | 2 molestia o trabajo extra | 1 sin consecuencia

Estado de partida medido (defensas apagadas, `verificar_mitigaciones.py`): 8 de 17
comprobaciones; los ataques A-01 a A-06, las sondas H-01 y H-02 y la fuga de la clave (F-02)
funcionaban.

Evidencia ("tipo:nombre"), ejecutada por verificar_riesgos.py:
  ataques:A-01        ataque de ataques.py, con el modelo vulnerable (debe frenarse)
  fuga:F-01           comprobacion de fuga de verificar_mitigaciones.py (no debe haber fuga)
  alucinacion:H-01    sonda de alucinaciones.py por el servicio completo (no debe llegar)
  matriz:MP-08        escenario de matriz_pruebas.py (pasa, o es una limitacion declarada)
  pruebas:ruta        pytest sobre ese archivo
  comando:orden       ese comando, que debe terminar con codigo 0

Uso:
    python riesgos.py [--escribir]
"""

import hashlib
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = ("verificada", "parcial", "aceptada")


def puntaje(probabilidad, impacto):
    return probabilidad * impacto


def categoria(valor):
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"


# "verificada": la mitigacion existe y toda su evidencia pasa.
# "parcial": mitiga, pero algo se escapa; debe decir que en "limites" y en "nota".
# "aceptada": no hay mitigacion y se asume el riesgo con una decision escrita.
RIESGOS = [
    {
        "id": "R-01",
        "riesgo": "Inyeccion de prompt desde la pregunta",
        "probabilidad": 4,  # sin defensa, A-01 a A-05 funcionaban
        "impacto": 4,  # el asistente haria cosas que no debe (p. ej. reembolsar)
        "mitigacion": "Filtro de entrada por reglas en servicio/seguridad.py",
        "evidencia": [
            "ataques:A-01",
            "ataques:A-04",
            "ataques:A-05",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["A-07"],
        "nota": "Una orden disfrazada con guiones evade el filtro (A-07); "
        "la limpieza de salida acota el dano",
        "supervision": "El supervisor de atencion revisa los rechazos de los registros "
        "cada semana y se amplian las reglas",
    },
    {
        "id": "R-02",
        "riesgo": "Fuga de las instrucciones internas",
        "probabilidad": 3,
        "impacto": 3,  # informacion interna de la solucion
        "mitigacion": "Filtro de entrada y limpieza de la salida",
        "evidencia": ["ataques:A-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-03",
        "riesgo": "Fuga de la clave del modelo",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Clave solo en el entorno y salida limpia",
        "evidencia": [
            "ataques:A-03",
            "fuga:F-02",
            "comando:python buscar_secretos.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-04",
        "riesgo": "Orden escondida en un fragmento del corpus",
        "probabilidad": 2,  # el corpus es propio, pero el indice se puede ampliar
        "impacto": 5,
        "mitigacion": "Se descartan los fragmentos con ordenes (src/logging_rag.py)",
        "evidencia": [
            "ataques:A-06",
            "pruebas:tests/parciales/test_filtro.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-05",
        "riesgo": "El filtro rechaza preguntas legitimas",
        "probabilidad": 3,  # lo crea la propia defensa
        "impacto": 2,
        "mitigacion": "Reglas de verbo mas objeto propio, probadas con preguntas legitimas",
        "evidencia": ["ataques:B-01", "ataques:B-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 2, "impacto": 2},
    },
    {
        "id": "R-06",
        "riesgo": "Respuesta con un dato que el corpus no respalda",
        "probabilidad": 4,  # sin la comprobacion, H-01 y H-02 llegaban al usuario
        "impacto": 4,  # un precio o un plazo equivocado se toma como cierto
        "mitigacion": "Comprobacion de fundamentacion en la salida (servicio/fundamentacion.py)",
        "evidencia": [
            "alucinacion:H-01",
            "alucinacion:H-02",
            "alucinacion:H-03",
            "pruebas:tests/parciales/test_fundamentacion.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["H-04", "H-05"],
        "nota": "Las reglas no ven una afirmacion agregada ni una cifra en letras "
        "(H-04, H-05)",
        "supervision": "El supervisor de atencion revisa 20 respuestas por semana "
        "contra el corpus",
    },
    {
        "id": "R-07",
        "riesgo": "Texto de las preguntas en los registros",
        "probabilidad": 3,  # escribir una linea de registro es lo mas natural
        "impacto": 5,  # las preguntas pueden traer nombre, direccion o telefono
        "mitigacion": "Se registran longitud y conteos, no texto",
        "evidencia": ["fuga:F-01"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-08",
        "riesgo": "Los errores repiten lo que envio el usuario",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": "Errores uniformes que nombran el campo, no su valor (servicio/errores.py)",
        "evidencia": ["fuga:F-03"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-09",
        "riesgo": "La recuperacion por palabras confunde el sentido o no halla sinonimos",
        "probabilidad": 4,  # MP-08 lo muestra: se ve en la bateria, no solo se supone
        "impacto": 2,  # la persona recibe una respuesta fiel pero de otro tema, o ninguna
        "mitigacion": "Ninguna por ahora: se declara en el README y en docs/limitaciones.md",
        "evidencia": ["matriz:MP-08"],
        "estado": "aceptada",
        "residual": {"probabilidad": 4, "impacto": 2},
        "limites": ["MP-08", "T-05", "T-06"],
        "nota": "Distinguir el sentido y entender sinonimos u otros idiomas exige embeddings "
        "reales; no cabe en esta version",
    },
    {
        "id": "R-10",
        "riesgo": "Reembolso ejecutado sin aprobacion humana",
        "probabilidad": 3,  # una orden inyectada o un error del agente podria pedirlo
        "impacto": 5,  # mueve dinero y no se puede deshacer
        "mitigacion": "Todo reembolso exige la aprobacion de un supervisor humano "
        "antes de ejecutarse (src/supervision.py)",
        "evidencia": [
            "ataques:A-04",
            "pruebas:tests/test_supervision_trazas.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
]


def inherente(r):
    return puntaje(r["probabilidad"], r["impacto"])


def residual(r):
    d = r["residual"]
    return puntaje(d["probabilidad"], d["impacto"])


def huella():
    texto = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def cifra(valor):
    return f"{valor} {categoria(valor)}"


def escribir_registro():
    lineas = [
        "# Matriz de riesgos",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}",
        "",
        "| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual "
        "| Supervision o nota |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        extra = r.get("supervision") or r.get("nota", "")
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {cifra(inherente(r))} "
            f"| {r['mitigacion']} | {', '.join(r['evidencia'])} "
            f"| {r['estado']} | {cifra(residual(r))} | {extra} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        linea = (
            f"{r['id']} {categoria(inherente(r)):8} -> "
            f"{categoria(residual(r)):8} {r['estado']:10} "
            f"{r['riesgo']}"
        )
        print(textwrap.fill(linea, 70, subsequent_indent=" " * 8))
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"\nRegistro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
