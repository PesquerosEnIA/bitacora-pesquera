"""La conversion de posiciones: lo literal se conserva, el decimal se calcula."""
import pytest

from app.geo import a_decimal, dentro_de_chubut


@pytest.mark.parametrize("literal,esperado", [
    ("43 12.5 S", -43.208333),
    ("43°12,5'S", -43.208333),
    ("43 12 30 S", -43.208333),
    ("-43.208333", -43.208333),
    ("65 30 W", -65.5),
    ("42 00 S", -42.0),
])
def test_convierte_formatos_del_papel(literal, esperado):
    assert a_decimal(literal) == pytest.approx(esperado, abs=1e-5)


@pytest.mark.parametrize("basura", [None, "", "   ", "ilegible", "43°1?'S", "43 75 S", "999"])
def test_lo_que_no_se_entiende_no_se_adivina(basura):
    """Devolver None es correcto. Inventar un numero plausible seria el error grave."""
    assert a_decimal(basura) is None


def test_jurisdiccion_de_chubut():
    assert dentro_de_chubut(-44.0) is True     # Golfo San Jorge
    assert dentro_de_chubut(-42.0) is True     # limite norte, incluido
    assert dentro_de_chubut(-46.0) is True     # limite sur, incluido
    assert dentro_de_chubut(-41.9) is False    # Rio Negro
    assert dentro_de_chubut(-47.0) is False    # Santa Cruz
    assert dentro_de_chubut(None) is None      # no se pudo determinar: no es False
