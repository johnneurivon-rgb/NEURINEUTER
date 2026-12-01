import json

import pytest

from neurineuter.generation.camera_exporter import (
    camera_to_dict,
    export_camera_config,
)
from neurineuter.sensors.base import SensorConfig
from neurineuter.sensors.camera import CameraSensor
from neurineuter.world.vector import Vector3


def create_camera():
    config = SensorConfig(
        name="Front_Camera",
        sensor_type="camera",
        position=Vector3(1.0, 2.0, 3.0),
        metadata={"purpose": "synthetic_data"},
    )

    return CameraSensor(
        config,
        width=1920,
        height=1080,
        field_of_view=75.0,
        rotation=Vector3(0.0, 0.0, 90.0),
    )


def test_camera_to_dict():
    camera = create_camera()

    data = camera_to_dict(camera)

    assert data["coordinate_system"] == "z_up"
    assert data["camera"]["name"] == "Front_Camera"
    assert data["camera"]["resolution"] == {
        "width": 1920,
        "height": 1080,
    }


def test_camera_to_dict_exports_position():
    camera = create_camera()

    data = camera_to_dict(camera)

    assert data["camera"]["position"] == {
        "x": 1.0,
        "y": 2.0,
        "z": 3.0,
    }


def test_camera_to_dict_exports_rotation():
    camera = create_camera()

    data = camera_to_dict(camera)

    assert data["camera"]["rotation"] == {
        "x": 0.0,
        "y": 0.0,
        "z": 90.0,
    }


def test_camera_to_dict_exports_metadata():
    camera = create_camera()

    data = camera_to_dict(camera)

    assert data["camera"]["metadata"] == {
        "purpose": "synthetic_data",
    }


def test_export_camera_config_creates_json(tmp_path):
    camera = create_camera()
    output = tmp_path / "camera.json"

    result = export_camera_config(camera, output)

    assert result == output
    assert output.exists()

    with output.open(encoding="utf-8") as file:
        data = json.load(file)

    assert data["camera"]["name"] == "Front_Camera"


def test_export_camera_config_creates_parent_directories(tmp_path):
    camera = create_camera()
    output = tmp_path / "nested" / "folder" / "camera.json"

    export_camera_config(camera, output)

    assert output.exists()


def test_export_camera_config_rejects_non_json_metadata(tmp_path):
    config = SensorConfig(
        name="Invalid_Camera",
        sensor_type="camera",
        metadata={"invalid": object()},
    )
    camera = CameraSensor(config)

    with pytest.raises(ValueError, match="cannot be exported"):
        export_camera_config(camera, tmp_path / "camera.json")


def test_camera_to_dict_rejects_non_finite_rotation():
    camera = create_camera()
    camera.rotation = Vector3(float("nan"), 0.0, 0.0)

    with pytest.raises(ValueError, match="non-finite"):
        camera_to_dict(camera)
