
import pytest

from neurineuter.sensors.base import SensorConfig
from neurineuter.sensors.position import PositionSensor
from neurineuter.world.object import WorldObject
from neurineuter.world.vector import Vector3
from neurineuter.world.world import World


def create_test_world():
    world = World(name="Test World")

    building = WorldObject(
        name="Building",
        object_type="building",
    )
    building.set_position(10, 5, 0)

    vehicle = WorldObject(
        name="Vehicle",
        object_type="vehicle",
    )
    vehicle.set_position(2, 0, 0)

    world.add_object(building)
    world.add_object(vehicle)

    return world


def create_sensor(world):
    config = SensorConfig(
        name="Position Sensor",
        sensor_type="position",
    )

    return PositionSensor(config, world)


def test_position_sensor_captures_objects():
    world = create_test_world()
    sensor = create_sensor(world)

    observation = sensor.capture()

    assert observation.data["world_name"] == "Test World"
    assert observation.data["object_count"] == 2
    assert len(observation.data["objects"]) == 2


def test_position_sensor_captures_coordinates():
    world = create_test_world()
    sensor = create_sensor(world)

    observation = sensor.capture()

    building = observation.data["objects"][0]

    assert building["position"] == {
        "x": 10,
        "y": 5,
        "z": 0,
    }


def test_position_sensor_captures_object_identity():
    world = create_test_world()
    sensor = create_sensor(world)

    observation = sensor.capture()

    building = observation.data["objects"][0]

    assert building["name"] == "Building"
    assert building["object_type"] == "building"


def test_position_sensor_records_observations():
    world = create_test_world()
    sensor = create_sensor(world)

    sensor.capture()

    assert len(sensor.observations) == 1


def test_disabled_position_sensor_cannot_capture():
    world = create_test_world()

    config = SensorConfig(
        name="Position Sensor",
        sensor_type="position",
        enabled=False,
    )

    sensor = PositionSensor(config, world)

    with pytest.raises(RuntimeError):
        sensor.capture()


def test_position_sensor_rejects_wrong_type():
    world = create_test_world()

    config = SensorConfig(
        name="Camera",
        sensor_type="camera",
    )

    with pytest.raises(ValueError):
        PositionSensor(config, world)
