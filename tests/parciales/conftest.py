"""Deja `src/` en la ruta de importacion para las pruebas parciales de los componentes del RAG."""

import sys
from pathlib import Path

SRC = str(Path(__file__).resolve().parent.parent.parent / "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
