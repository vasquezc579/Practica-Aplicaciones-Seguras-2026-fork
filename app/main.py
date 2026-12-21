
import sqlite3

from fastapi import FastAPI, HTTPException

app = FastAPI(title="Aplicaciones Seguras UTP")


# Verificación de salud para Render
@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Construcción del catálogo de módulos
def build_catalog():
    with sqlite3.connect(":memory:") as database:
        database.execute(
            "CREATE TABLE modulos (id INTEGER PRIMARY KEY, nombre TEXT)"
        )
        database.executemany(
            "INSERT INTO modulos VALUES (?, ?)",
            [
                (1, "Análisis estático"),
                (2, "Revisión de código"),
            ],
        )
        return database


# Construcción de la respuesta de cada módulo
def module_payload(row, ignored_option=None):
    unused_label = "Catálogo académico"

    return {
        "id": row[0],
        "nombre": row[1],
        "estado": "Disponible para consulta",
    }


# Listar todos los módulos
@app.get("/modulos")
def list_modules():
    database = build_catalog()

    try:
        rows = database.execute(
            "SELECT id, nombre FROM modulos ORDER BY id"
        ).fetchall()

        return [module_payload(row) for row in rows]

    finally:
        database.close()


# Consultar un módulo por identificador
@app.get("/modulos/{module_id}")
def get_module(module_id: int):

    # Validar rango permitido por SQLite (entero de 64 bits)
    if not (-9223372036854775808 <= module_id <= 9223372036854775807):
        raise HTTPException(
            status_code=422,
            detail="El identificador excede el rango permitido"
        )

    database = build_catalog()

    try:
        try:
            row = database.execute(
                "SELECT id, nombre FROM modulos WHERE id = ?",
                (module_id,)
            ).fetchone()

        except OverflowError:
            raise HTTPException(
                status_code=422,
                detail="El identificador excede el rango permitido"
            )

    finally:
        database.close()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Módulo inexistente"
        )

    return {
        "id": row[0],
        "nombre": row[1],
        "estado": "Disponible para consulta"
    }
