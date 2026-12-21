
from fastapi.testclient import TestClient

from app.main import app
from app.muestras import codigo_de_demostracion, huella_de_ficha_ficticia


client = TestClient(app)


# Prueba de disponibilidad de la API
def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


# Prueba de listado de módulos
def test_list_modules():
    response = client.get("/modulos")

    assert response.status_code == 200
    assert [module["id"] for module in response.json()] == [1, 2]


# Prueba de consulta de un módulo existente
def test_get_module_matches_catalog():
    response = client.get("/modulos/1")

    assert response.status_code == 200
    assert response.json() == client.get("/modulos").json()[0]


# Prueba de módulo inexistente
def test_missing_module():
    response = client.get("/modulos/99")

    assert response.status_code == 404
    assert response.json() == {"detail": "Módulo inexistente"}


# Prueba de identificador alfanumérico
def test_invalid_module_id():
    response = client.get("/modulos/abc")

    assert response.status_code == 422


# Prueba de identificador extremadamente grande
def test_module_id_exceeds_sqlite_limit():
    response = client.get(
        "/modulos/999999999999999999999999999999"
    )

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "El identificador excede el rango permitido"
    )


# Prueba de identificador negativo
def test_negative_module_id():
    response = client.get("/modulos/-1")

    assert response.status_code == 404


# Prueba de muestras offline
def test_offline_samples():
    assert len(huella_de_ficha_ficticia()) == 32
    assert 100000 <= codigo_de_demostracion() <= 999999
