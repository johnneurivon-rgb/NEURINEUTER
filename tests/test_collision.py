
import pytest

from neurineuter.physics.collider import BoxCollider
from neurineuter.physics.collision import CollisionEngine
from neurineuter.world.object import WorldObject
from neurineuter.world.vector import Vector3
from neurineuter.world.world import World


def create_world_with_two_objects():
    world = World(name="collision_test_world")

    first = WorldObject(name="first")
    second = WorldObject(name="second")

    world.add_object(first)
    world.add_object(second)

    return world, first, second


def test_default_collider():
    collider = BoxCollider()

    assert collider.half_extents == Vector3(0.5, 0.5, 0.5)


def test_invalid_collider_dimensions():
    with pytest.raises(ValueError):
        BoxCollider(half_extents=Vector3(-1, 0.5, 0.5))


def test_overlapping_objects():
    world, first, second = create_world_with_two_objects()

    second.set_position(0.5, 0, 0)

    engine = CollisionEngine()
    engine.add_collider(first)
    engine.add_collider(second)

    collisions = engine.detect_collisions(world)

    assert len(collisions) == 1


def test_separated_objects():
    world, first, second = create_world_with_two_objects()

    second.set_position(5, 0, 0)

    engine = CollisionEngine()
    engine.add_collider(first)
    engine.add_collider(second)

    assert engine.detect_collisions(world) == []


def test_touching_objects_count_as_collision():
    world, first, second = create_world_with_two_objects()

    second.set_position(1, 0, 0)

    engine = CollisionEngine()
    engine.add_collider(first)
    engine.add_collider(second)

    assert len(engine.detect_collisions(world)) == 1


def test_duplicate_collider_rejected():
    world, first, second = create_world_with_two_objects()

    engine = CollisionEngine()
    engine.add_collider(first)

    with pytest.raises(ValueError):
        engine.add_collider(first)


def test_remove_collider():
    world, first, second = create_world_with_two_objects()

    engine = CollisionEngine()
    collider = BoxCollider()

    engine.add_collider(first, collider)

    removed = engine.remove_collider(first.object_id)

    assert removed is collider
    assert first.object_id not in engine.colliders


def test_missing_world_object():
    world, first, second = create_world_with_two_objects()

    engine = CollisionEngine()
    engine.add_collider(first)

    empty_world = World(name="empty")

    with pytest.raises(KeyError):
        engine.detect_collisions(empty_world)
