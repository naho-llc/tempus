from app.validators import validate_credentials, validate_search, validate_task


def test_task_valida():
    assert validate_task("Estudiar", "Cap. 3", "2026-12-15", "alta") == []


def test_task_titulo_vacio_y_fecha_invalida():
    errs = validate_task("", "x", "no-es-fecha", "alta")
    assert len(errs) == 2


def test_task_prioridad_y_fecha_fuera_de_rango():
    assert validate_task("A", "", "1999-01-01", "urgente")


def test_credenciales_debiles():
    assert validate_credentials("ab", "123")


def test_busqueda_larga():
    _, errs = validate_search("a" * 60)
    assert errs
