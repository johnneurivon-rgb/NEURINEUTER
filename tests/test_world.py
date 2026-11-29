import pytest

from neurineuter.world.vector import Vector3
from neurineuter.world.transform import Transform
from neurineuter.world.object import WorldObject
from neurineuter.world.world import World
from neurineuter.world.manager import WorldManager


def test_vector_distance():
    a = Vector3(0, 0, 0)
    b = Vector3(3, 4, 0)

    assert a.distance_to(b) == 5


def test_vector_addition():
    result = Vector3(1, 2, 3) + Vector3(4, 5, 6)

    assert result == Vector3(5, 7, 9)


def test_transform_defaults():
    transform = Transform()

    assert transform.position == Vector3(0, 0, 0)
    assert transform.scale == Vector3(1, 1, 1)


def test_world_object():
    obj = WorldObject(name="robot")

    obj.set_position(2, 3, 4)

    assert obj.transform.position == Vector3(2, 3, 4)
    assert obj.object_type == "generic"


def test_add_and_get_object():
    world = World(name="genesis_world")
    obj = WorldObject(name="robot")

    world.add_object(obj)

    assert world.object_count() == 1
    assert world.get_object(obj.object_id) is obj


def test_remove_object():
    world = World(name="test_world")
    obj = WorldObject(name="tree")

    world.add_object(obj)
    removed = world.remove_object(obj.object_id)

    assert removed is obj
    assert world.object_count() == 0


def test_world_manager():
    manager = WorldManager()
    world = manager.create_world("genesis_world")

    assert manager.get_world("genesis_world") is world


def test_duplicate_world():
    manager = WorldManager()
    manager.create_world("genesis_world")

    with pytest.raises(ValueError):
        manager.create_world("genesis_world")


def test_missing_world():
    manager = WorldManager()

    with pytest.raises(KeyError):
        manager.get_world("unknown_world")