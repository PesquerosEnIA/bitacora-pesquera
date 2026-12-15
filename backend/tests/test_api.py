"""El recorrido completo de la prueba: ficha de foto, referencia humana,
lectura del modelo, comparacion y veredicto por campo."""
import pytest
from fastapi.testclient import TestClient

from app.db import crear_tablas, motor
from app.main import app
from app.modelos import Correccion, Foto, Transcripcion, Valor


@pytest.fixture
def cliente():
    crear_tablas()
    with motor.begin() as cx:
        for tabla in (Correccion.__table__, Valor.__table__,
                      Transcripcion.__table__, Foto.__table__):
            cx.execute(tabla.delete())
    return TestClient(app)


def valores(**campos):
    return [{"nivel": "marea", "campo": k, "ruta": "marea", "valor": v}
            for k, v in campos.items()]


def test_salud_declara_las_reglas_activas(cliente):
    datos = cliente.get("/api/salud").json()
    assert datos["estado"] == "ok"
    assert set(datos["reglas_activas"]) == {1, 3, 6, 8, 9, 10, 12}


def test_el_esquema_se_sirve_desde_el_json_del_repo(cliente):
    datos = cliente.get("/api/esquema").json()
    nombres = {c["nombre"] for c in datos["campos"]}
    assert {"embarcacion_nombre", "rect_latitud", "cuadricula", "n_lance"} <= nombres
    # Las reglas inactivas viajan con su motivo, para que nadie las de por hechas.
    inactivas = [r for r in datos["reglas"] if not r["activa"]]
    assert inactivas and all(r["motivo_inactiva"] for r in inactivas)


def test_rechaza_un_campo_que_no_existe_en_el_esquema(cliente):
    cliente.post("/api/fotos", json={"id": "foto_01", "tipo_doc": "parte", "perfil": "buenas"})
    r = cliente.put("/api/fotos/foto_01/transcripcion", json={
        "origen": "referencia",
        "valores": [{"nivel": "marea", "campo": "campo_inventado", "valor": "x"}],
    })
    assert r.status_code == 422
    assert "campos.json" in r.json()["detail"]


def test_recorrido_completo_y_veredicto_por_campo(cliente):
    cliente.post("/api/fotos", json={"id": "foto_01", "tipo_doc": "parte", "perfil": "buenas"})

    cliente.put("/api/fotos/foto_01/transcripcion", json={
        "origen": "referencia",
        "valores": valores(embarcacion_nombre="BUQUE DE PRUEBA",
                           embarcacion_matricula="00000",
                           armador="ARMADORA FICTICIA SA"),
    })
    cliente.put("/api/fotos/foto_01/transcripcion", json={
        "origen": "lectura", "version_lectura": "modelo-x/prompt-v1",
        "valores": [
            {"nivel": "marea", "campo": "embarcacion_nombre",
             "valor": "  buque de prueba  ", "confianza": "alta"},   # ok: formato, no contenido
            {"nivel": "marea", "campo": "embarcacion_matricula",
             "valor": "00009", "confianza": "alta"},                 # error
            {"nivel": "marea", "campo": "armador",
             "valor": None, "confianza": "baja"},                    # vacio
        ],
    })

    comp = {c["campo"]: c for c in cliente.get("/api/evaluacion/comparacion").json()}
    assert comp["embarcacion_nombre"]["resultado"] == "ok"
    assert comp["embarcacion_matricula"]["resultado"] == "error"
    assert comp["armador"]["resultado"] == "vacio"

    resumen = cliente.get("/api/evaluacion/resumen").json()
    por_campo = {c["campo"]: c for c in resumen["por_campo"]}
    assert por_campo["embarcacion_nombre"]["veredicto"] == "automatizable"
    assert por_campo["embarcacion_matricula"]["veredicto"].startswith("NO automatizable")
    assert resumen["total_errores"] == 1
    # Con una muestra pequena, el resumen avisa de que no es una tasa publicable.
    assert resumen["muestra_pequena"] and resumen["aviso"]


def test_lo_ilegible_para_el_humano_no_cuenta_contra_el_modelo(cliente):
    cliente.post("/api/fotos", json={"id": "foto_02", "tipo_doc": "parte", "perfil": "tachones"})
    cliente.put("/api/fotos/foto_02/transcripcion", json={
        "origen": "referencia",
        "valores": [{"nivel": "marea", "campo": "armador", "valor": None, "ilegible": True}],
    })
    cliente.put("/api/fotos/foto_02/transcripcion", json={
        "origen": "lectura", "version_lectura": "modelo-x/prompt-v1",
        "valores": [{"nivel": "marea", "campo": "armador", "valor": "LO QUE SEA"}],
    })
    campo = cliente.get("/api/evaluacion/resumen").json()["por_campo"][0]
    assert campo["ilegible"] == 1 and campo["evaluables"] == 0
    assert campo["veredicto"] == "sin datos"


def test_una_correccion_manual_pisa_el_veredicto_automatico(cliente):
    cliente.post("/api/fotos", json={"id": "foto_03", "tipo_doc": "parte", "perfil": "letra"})
    cliente.put("/api/fotos/foto_03/transcripcion", json={
        "origen": "referencia", "valores": valores(especie="LANGOSTINO")})
    cliente.put("/api/fotos/foto_03/transcripcion", json={
        "origen": "lectura", "version_lectura": "v1", "valores": valores(especie="LANGOST.")})

    assert cliente.get("/api/evaluacion/comparacion").json()[0]["resultado"] == "error"

    cliente.post("/api/evaluacion/correccion", json={
        "foto_id": "foto_03", "ruta": "marea", "campo": "especie",
        "resultado": "ok", "motivo": "Abreviatura habitual en el parte",
        "revisado_por": "revisor de prueba"})

    corregida = cliente.get("/api/evaluacion/comparacion").json()[0]
    assert corregida["resultado"] == "ok" and corregida["corregido_a_mano"] is True


def test_la_lectura_falla_explicando_que_decision_falta(cliente):
    """El stub no es un hueco de implementacion: las fotos no salen del
    proyecto sin aprobacion (AGENTS.md §9)."""
    cliente.post("/api/fotos", json={"id": "foto_04", "tipo_doc": "parte", "perfil": "buenas"})
    r = cliente.post("/api/fotos/foto_04/lectura")
    assert r.status_code == 409
    detalle = r.json()["detail"]
    assert "contrato" in detalle and "AGENTS.md" in detalle
