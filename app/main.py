@app.get("/modulos/{module_id}")
def get_module(module_id: int):

    # Validar que el identificador esté dentro del rango de SQLite
    if module_id > 9223372036854775807 or module_id < -9223372036854775808:
        raise HTTPException(
            status_code=422,
            detail="El identificador excede el rango permitido"
        )

    database = build_catalog()
    try:
        row = database.execute(
            "SELECT id, nombre FROM modulos WHERE id = ?", (module_id,)
        ).fetchone()
    finally:
        database.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Módulo inexistente")

    return {
        "id": row[0],
        "nombre": row[1],
        "estado": "Disponible para consulta"
    }