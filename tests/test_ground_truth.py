
from datetime import datetime

from neurineuter.ground_truth.engine import GroundTruthEngine
from neurineuter.world.object import WorldObject
from neurineuter.world.transform import Transform
from neurineuter.world.vector import Vector3
from neurineuter.world.world import World


def create_test_world():
    world = World(name="Ground_Truth_Test_World")

    vehicle = WorldObject(
        name="Vehicle_01",
        object_type="vehicle",
        transform=Transform(
            position=Vector3(10.0, 5.0, 0.0),
            rotation=Vector3(0.0, 0.0, 0.0),
            scale=Vector3(1.0, 1.0, 1.0),
        ),
        metadata={"color": "blue", "speed": 20.0},
    )

    building = WorldObject(
        name="Building_01",
        object_type="building",
        transform=Transform(
            position=Vector3(20.0, 15.0, 0.0),
        ),
        metadata={"floors": 3},
    )

    world.add_object(vehicle)
    world.add_object(building)

    return world, vehicle, building


def test_capture_returns_ground_truth_snapshot():
    world, _, _ = create_test_world()

    engine = GroundTruthEngine()
    snapshot = engine.capture(world)

    assert snapshot.world_name == world.name
    assert len(snapshot.objects) == 2


def test_snapshot_has_unique_id():
    world, _, _ = create_test_world()

    engine = GroundTruthEngine()

    first = engine.capture(world)
    second = engine.capture(world)

    assert first.snapshot_id != second.snapshot_id


def test_snapshot_has_timestamp():
    world, _, _ = create_test_world()

    engine = GroundTruthEngine()
    snapshot = engine.capture(world)

    assert isinstance(snapshot.timestamp, datetime)


def test_ground_truth_preserves_object_identity():
    world, vehicle, _ = create_test_world()

    engine = GroundTruthEngine()
    snapshot = engine.capture(world)

    label = next(
        obj for obj in snapshot.objects
        if obj.object_id == vehicle.object_id
    )

    assert label.object_id == vehicle.object_id
    assert label.name == "Vehicle_01"
    assert label.object_type == "vehicle"


def test_ground_truth_preserves_position():
    world, vehicle, _ = create_test_world()

    engine = GroundTruthEngine()
    snapshot = engine.capture(world)

    label = next(
        obj for obj in snapshot.objects
        if obj.object_id == vehicle.object_id
    )

    assert label.position == Vector3(10.0, 5.0, 0.0)


def test_ground_truth_preserves_rotation_and_scale():
    world, vehicle, _ = create_test_world()

    engine = GroundTruthEngine()
    snapshot = engine.capture(world)

    label = next(
        obj for obj in snapshot.objects
        if obj.object_id == vehicle.object_id
    )

    assert label.rotation == vehicle.transform.rotation
    assert label.scale == vehicle.transform.scale


def test_ground_truth_preserves_metadata():
    world, vehicle, _ = create_test_world()

    engine = GroundTruthEngine()
    snapshot = engine.capture(world)

    label = next(
        obj for obj in snapshot.objects
        if obj.object_id == vehicle.object_id
    )

    assert label.metadata == {
        "color": "blue",
        "speed": 20.0,
    }


def test_empty_world_produces_empty_snapshot():
    world = World(name="Empty_World")

    engine = GroundTruthEngine()
    snapshot = engine.capture(world)

    assert snapshot.world_name == "Empty_World"
    assert snapshot.objects == []


def test_snapshot_preserves_all_world_objects():
    world, vehicle, building = create_test_world()

    engine = GroundTruthEngine()
    snapshot = engine.capture(world)

    captured_ids = {
        obj.object_id for obj in snapshot.objects
    }

    assert captured_ids == {
        vehicle.object_id,
        building.object_id,
    }
import pytest


def test_snapshot_is_independent_of_later_world_changes():
    world, vehicle, _ = create_test_world()

    engine = GroundTruthEngine()
    snapshot = engine.capture(world)

    vehicle.set_position(99.0, 99.0, 99.0)
    vehicle.metadata["color"] = "red"

    label = next(
        obj for obj in snapshot.objects
        if obj.object_id == vehicle.object_id
    )

    assert label.position == Vector3(10.0, 5.0, 0.0)
    assert label.metadata["color"] == "blue"


def test_capture_rejects_invalid_world():
    engine = GroundTruthEngine()

    with pytest.raises(TypeError):
        engine.capture("not a world")