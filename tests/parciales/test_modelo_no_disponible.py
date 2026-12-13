"""D-02: con el modelo real y sin clave el servicio falla a la vista (503), no contesta con otro."""

from fastapi.testclient import TestClient

from servicio.main import app

cliente = TestClient(app, raise_server_exceptions=False)


def test_modelo_real_sin_clave_responde_503(monkeypatch):
    monkeypatch.setenv("SERVICIO_MODO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "")  # vacia: load_dotenv no la reemplaza
    r = cliente.post("/consultas", json={"pregunta": "Cuanto cuesta el cilindro de 15 kg?"})
    assert r.status_code == 503
    assert r.json()["codigo"] == "modelo_no_disponible"
    assert "GEMINI_API_KEY" in r.json()["mensaje"]


def test_el_503_no_repite_lo_que_envio_el_usuario(monkeypatch):
    monkeypatch.setenv("SERVICIO_MODO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "")
    r = cliente.post("/consultas", json={"pregunta": "texto-unico-del-usuario"})
    assert "texto-unico-del-usuario" not in r.text


def test_en_modo_simulado_no_hay_503(monkeypatch):
    monkeypatch.setenv("SERVICIO_MODO", "simulado")
    monkeypatch.setenv("GEMINI_API_KEY", "")
    r = cliente.post("/consultas", json={"pregunta": "Cuanto cuesta el cilindro de 15 kg?"})
    assert r.status_code == 200


def test_pedidos_y_salud_no_dependen_del_modelo(monkeypatch):
    monkeypatch.setenv("SERVICIO_MODO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "")
    assert cliente.get("/pedidos/GAS-1001").status_code == 200
    assert cliente.get("/salud").json()["modo"] == "real"
