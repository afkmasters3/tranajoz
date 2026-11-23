import pytest

from tareas import GestorTareas


@pytest.fixture
def gestor(tmp_path):
    return GestorTareas(tmp_path / "tareas.json")


def test_agregar_y_listar(gestor):
    gestor.agregar("Comprar pan")
    gestor.agregar("Llamar a mamá")
    assert [t.titulo for t in gestor.listar()] == ["Comprar pan", "Llamar a mamá"]


def test_titulo_vacio(gestor):
    with pytest.raises(ValueError):
        gestor.agregar("   ")


def test_completar_y_filtrar(gestor):
    t = gestor.agregar("Estudiar")
    gestor.agregar("Correr")
    gestor.completar(t.id)
    assert [x.titulo for x in gestor.listar(solo_pendientes=True)] == ["Correr"]


def test_eliminar_inexistente(gestor):
    with pytest.raises(KeyError):
        gestor.eliminar(99)


def test_persistencia(tmp_path):
    ruta = tmp_path / "tareas.json"
    GestorTareas(ruta).agregar("Persistir")
    assert GestorTareas(ruta).listar()[0].titulo == "Persistir"
