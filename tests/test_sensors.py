
import pytest

from neurineuter.sensors.base import (
    BaseSensor,
    SensorConfig,
    SensorObservation,
)
from neurineuter.world.vector import Vector3


class DummySensor(BaseSensor):
    """Simple sensor used for testing the base architecture."""

    def capture(self) -> SensorObservation:
        return self.record({"value": 42})


def test_sensor_config_defaults():
    config = SensorConfig(
        name="Test Camera",
        sensor_type="camera",
    )

    assert config.enabled is True
    assert config.update_rate == 1.0
    assert config.position == Vector3()


def test_sensor_config_rejects_empty_name():
    with pytest.raises(ValueError):
        SensorConfig(name="", sensor_type="camera")


def test_sensor_config_rejects_empty_type():
    with pytest.raises(ValueError):
        SensorConfig(name="Camera", sensor_type="")


def test_sensor_config_rejects_invalid_update_rate():
    with pytest.raises(ValueError):
        SensorConfig(
            name="Camera",
            sensor_type="camera",
            update_rate=0,
        )


def test_sensor_creation():
    config = SensorConfig(
        name="Position Sensor",
        sensor_type="position",
    )
    sensor = DummySensor(config)

    assert sensor.config == config
    assert sensor.sensor_id
    assert sensor.observations == []


def test_sensor_capture():
    sensor = DummySensor(
        SensorConfig(
            name="Test Sensor",
            sensor_type="test",
        )
    )

    observation = sensor.capture()

    assert observation.data == {"value": 42}
    assert observation.sensor_type == "test"
    assert observation.sensor_id == sensor.sensor_id
    assert len(sensor.observations) == 1


def test_observations_have_unique_ids():
    sensor = DummySensor(
        SensorConfig(name="Test", sensor_type="test")
    )

    first = sensor.capture()
    second = sensor.capture()

    assert first.observation_id != second.observation_id


def test_clear_observations():
    sensor = DummySensor(
        SensorConfig(name="Test", sensor_type="test")
    )

    sensor.capture()
    sensor.clear_observations()

    assert sensor.observations == []
