
import pytest

from neurineuter.physics.body import PhysicsBody
from neurineuter.physics.engine import PhysicsEngine
from neurineuter.world.object import WorldObject
from neurineuter.world.vector import Vector3
from neurineuter.world.world import World


def create_world_object():
    world = World(name="physics_test_world")
    obj = WorldObject(name="test_object")
    world.add_object(obj)

    return world, obj


def test_physics_body_defaults():
    body = PhysicsBody()

    assert body.mass == 1.0
    assert body.velocity == Vector3()
    assert body.use_gravity is True


def test_invalid_mass():
    with pytest.raises(ValueError):
        PhysicsBody(mass=0)


def test_apply_force():
    body = PhysicsBody(mass=2.0)
    body.apply_force(Vector3(10, 0, 0))

    assert body.accumulated_force == Vector3(10, 0, 0)


def test_force_changes_velocity():
    world, obj = create_world_object()
    engine = PhysicsEngine(gravity=Vector3())
    body = PhysicsBody(mass=2.0, use_gravity=False)

    engine.add_body(obj, body)
    body.apply_force(Vector3(10, 0, 0))

    engine.step(world, 1.0)

    assert body.velocity == Vector3(5, 0, 0)


def test_physics_updates_position():
    world, obj = create_world_object()
    engine = PhysicsEngine(gravity=Vector3())
    body = PhysicsBody(
        velocity=Vector3(2, 0, 0),
        use_gravity=False,
    )

    engine.add_body(obj, body)
    engine.step(world, 1.0)

    assert obj.transform.position == Vector3(2, 0, 0)


def test_gravity_changes_velocity():
    world, obj = create_world_object()
    engine = PhysicsEngine()
    body = PhysicsBody()

    engine.add_body(obj, body)
    engine.step(world, 1.0)

    assert body.velocity.z == pytest.approx(-9.81)


def test_static_object_does_not_move():
    world, obj = create_world_object()
    engine = PhysicsEngine()
    body = PhysicsBody(is_static=True)

    engine.add_body(obj, body)
    body.apply_force(Vector3(100, 0, 0))
    engine.step(world, 1.0)

    assert obj.transform.position == Vector3()
    assert body.velocity == Vector3()


def test_forces_reset_after_update():
    world, obj = create_world_object()
    engine = PhysicsEngine(gravity=Vector3())
    body = PhysicsBody(use_gravity=False)

    engine.add_body(obj, body)
    body.apply_force(Vector3(10, 0, 0))
    engine.step(world, 1.0)

    assert body.accumulated_force == Vector3()


def test_invalid_time_step():
    world, obj = create_world_object()
    engine = PhysicsEngine()

    with pytest.raises(ValueError):
        engine.step(world, 0)


def test_remove_physics_body():
    world, obj = create_world_object()
    engine = PhysicsEngine()
    body = PhysicsBody()

    engine.add_body(obj, body)
    removed = engine.remove_body(obj.object_id)

    assert removed is body
    assert obj.object_id not in engine.bodies


def test_non_finite_force_rejected():
    body = PhysicsBody()

    with pytest.raises(ValueError):
        body.apply_force(Vector3(float("nan"), 0, 0))


def test_non_finite_gravity_rejected():
    with pytest.raises(ValueError):
        PhysicsEngine(
            gravity=Vector3(0, 0, float("inf"))
        )
