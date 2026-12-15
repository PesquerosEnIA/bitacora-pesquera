"""Las reglas de "lo dudoso". Lo que se prueba aqui es que marcan lo que deben
y, sobre todo, que NO marcan lo que no deben: una regla con falsas alarmas
entrena a la gente a aprobar sin mirar (AGENTS.md §7)."""
from app.dominio import Captura, Cuadricula, Documento, Lance, Valor
from app.reglas import evaluar, regla_10_acta_descarga


def v(x, confianza="alta"):
    return Valor(x, confianza)


def parte_sano() -> Documento:
    return Documento(
        foto_id="foto_01", tipo_doc="parte",
        marea={
            "embarcacion_nombre": v("BUQUE DE PRUEBA"),
            "embarcacion_matricula": v("00000"),
            "armador": v("ARMADORA FICTICIA SA"),
            "viaje_anual_nro": v(3),
            "puerto_zarpada": v("PUERTO FICTICIO"), "fecha_zarpada": v("2026-03-01"),
            "hora_zarpada": v("06:00"),
            "puerto_desembarque": v("PUERTO FICTICIO"), "fecha_desembarque": v("2026-03-05"),
            "hora_desembarque": v("18:00"),
            "arte_pesca": v("ARRASTRE"), "firma_patron": v("PATRON FICTICIO"),
        },
        cuadriculas=[Cuadricula(
            rect_latitud=v("45 00 S"), rect_longitud=v("65 00 W"),
            cuadricula=v("1"), cantidad_lances=v(2), tiempo_pesca=v(7.5),
            capturas=[
                Captura(especie=v("LANGOSTINO"), kilos=v(1200), captura_total_kg=v(1500)),
                Captura(especie=v("MERLUZA"), kilos=v(300)),
            ],
        )],
        lances=[
            Lance(n_lance=v(1), fecha_lance=v("2026-03-02"), hora_inicio=v("08:00"),
                  hora_fin=v("12:00"), lat_inicio=v("45 00 S")),
            Lance(n_lance=v(2), fecha_lance=v("2026-03-03"), hora_inicio=v("07:00"),
                  hora_fin=v("11:30"), lat_inicio=v("45 10 S")),
        ],
    )


def test_un_parte_correcto_no_dispara_nada():
    res = evaluar(parte_sano())
    assert res.hallazgos == [], [h.mensaje for h in res.hallazgos]
    assert res.estado == "leido"


def test_regla_1_campo_obligatorio_vacio():
    parte = parte_sano()
    parte.marea["embarcacion_matricula"] = v(None)
    res = evaluar(parte)
    assert [h.regla for h in res.hallazgos] == [1]
    assert "embarcacion_matricula" in res.hallazgos[0].mensaje


def test_regla_1_no_confunde_vacio_con_cero():
    """Un cero es un dato; un None es un hueco. Confundirlos borraria capturas."""
    parte = parte_sano()
    parte.cuadriculas[0].capturas[1].kilos = v(0)
    parte.cuadriculas[0].capturas[0].captura_total_kg = v(1200)
    res = evaluar(parte)
    assert not [h for h in res.hallazgos if h.regla == 1]


def test_regla_3_posicion_fuera_de_chubut():
    parte = parte_sano()
    parte.lances[0].lat_inicio = v("47 30 S")      # Santa Cruz
    res = evaluar(parte)
    assert [h.regla for h in res.hallazgos] == [3]
    assert "fuera" in res.hallazgos[0].mensaje


def test_regla_3_marca_la_posicion_ilegible_sin_inventarla():
    parte = parte_sano()
    parte.lances[0].lat_inicio = v("4?°1x'S")
    res = evaluar(parte)
    assert [h.regla for h in res.hallazgos] == [3]
    assert "no interpretable" in res.hallazgos[0].mensaje


def test_regla_6_suma_distinta_del_total_declarado():
    parte = parte_sano()
    parte.cuadriculas[0].capturas[0].captura_total_kg = v(1800)   # 1200+300 != 1800
    res = evaluar(parte)
    reglas = [h.regla for h in res.hallazgos]
    assert 6 in reglas
    hallazgo = next(h for h in res.hallazgos if h.regla == 6)
    # La tolerancia de negocio todavia no existe: el hallazgo debe decirlo.
    assert hallazgo.parametro_sin_confirmar is True


def test_regla_8_lance_fuera_de_la_marea():
    parte = parte_sano()
    parte.lances[1].fecha_lance = v("2026-03-09")   # posterior al desembarque
    res = evaluar(parte)
    assert 8 in [h.regla for h in res.hallazgos]


def test_regla_8_fin_antes_que_inicio():
    parte = parte_sano()
    parte.lances[0].hora_fin = v("05:00")
    res = evaluar(parte)
    hallazgo = next(h for h in res.hallazgos if h.regla == 8)
    # No decide si es cruce de medianoche: lo deja para una persona.
    assert "medianoche" in hallazgo.mensaje


def test_regla_9_lance_repetido_y_salteado():
    parte = parte_sano()
    parte.lances.append(Lance(n_lance=v(2)))     # repetido
    parte.lances.append(Lance(n_lance=v(5)))     # saltea 3 y 4
    res = evaluar(parte)
    mensajes = " ".join(h.mensaje for h in res.hallazgos if h.regla == 9)
    assert "repetido" in mensajes and "[3, 4]" in mensajes


def test_regla_10_usa_la_tolerancia_de_la_ley():
    """Ley IX N° 157, art. 20 inc. r: 10% peces, 6% crustaceos."""
    parte = parte_sano()
    grupos = {"MERLUZA": "pez", "LANGOSTINO": "crustaceo"}

    # Merluza: 300 declarados vs 320 en acta = 6.25%, dentro del 10%.
    assert regla_10_acta_descarga(parte, {"MERLUZA": 320}, grupos) == []

    # Merluza: 300 vs 360 = 16.7%, fuera del 10%.
    assert len(regla_10_acta_descarga(parte, {"MERLUZA": 360}, grupos)) == 1

    # Langostino: 1200 vs 1300 = 7.7%, fuera del limite de crustaceos.
    assert len(regla_10_acta_descarga(parte, {"LANGOSTINO": 1300}, grupos)) == 1


def test_regla_10_sin_saber_el_grupo_aplica_lo_mas_estricto_y_lo_dice():
    parte = parte_sano()
    hallazgos = regla_10_acta_descarga(parte, {"MERLUZA": 320}, grupo_especie=None)
    assert len(hallazgos) == 1
    assert hallazgos[0].parametro_sin_confirmar is True
    assert "sin determinar" in hallazgos[0].mensaje


def test_regla_12_parte_contra_bitacora():
    parte = parte_sano()
    bitacora = Documento(
        foto_id="foto_02", tipo_doc="bitacora",
        lances=[Lance(n_lance=v(1), capturas=[Captura(especie=v("LANGOSTINO"), kilos=v(1100))])],
    )
    res = evaluar(parte, bitacora=bitacora)
    assert 12 in [h.regla for h in res.hallazgos]   # 1500 en el parte vs 1100 en la bitacora


def test_las_reglas_inactivas_se_declaran_con_motivo():
    """Una regla apagada y visible es mejor que una con un umbral inventado."""
    res = evaluar(parte_sano())
    for regla in (2, 4, 5, 7, 11):
        assert regla in res.reglas_omitidas
        assert res.reglas_omitidas[regla]
