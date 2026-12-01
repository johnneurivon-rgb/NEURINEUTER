import pytest

from neurineuter.sensors.base import SensorConfig
from neurineuter.sensors.camera import CameraSensor
from neurineuter.world.vector import Vector3


def create_camera(**kwargs):
    config = SensorConfig(
        name="Front_Camera",
        sensor_type="camera",
        position=Vector3(1.0, 2.0, 3.0),
    )
    return CameraSensor(config, **kwargs)


def test_camera_default_configuration():
    camera = create_camera()

    assert camera.width == 640
    assert camera.height == 480
    assert camera.field_of_view == 90.0
    assert camera.near_clip == 0.1
    assert camera.far_clip == 1000.0


def test_camera_custom_configuration():
    camera = create_camera(
        width=1920,
        height=1080,
        field_of_view=75.0,
    )

    assert camera.width == 1920
    assert camera.height == 1080
    assert camera.field_of_view == 75.0


@pytest.mark.parametrize("width", [0, -1, 1.5, True])
def test_camera_rejects_invalid_width(width):
    with pytest.raises(ValueError):
        create_camera(width=width)


@pytest.mark.parametrize("height", [0, -1, 1.5, True])
def test_camera_rejects_invalid_height(height):
    with pytest.raises(ValueError):
        create_camera(height=height)


@pytest.mark.parametrize("fov", [0, 180, -10, 200, float("nan")])
def test_camera_rejects_invalid_field_of_view(fov):
    with pytest.raises(ValueError):
        create_camera(field_of_view=fov)


def test_camera_rejects_invalid_clipping_distances():
    with pytest.raises(ValueError):
        create_camera(near_clip=0)

    with pytest.raises(ValueError):
        create_camera(near_clip=10, far_clip=5)


def test_camera_captures_configuration():
    camera = create_camera()
    observation = camera.capture()

    assert observation.sensor_type == "camera"
    assert observation.data["camera_name"] == "Front_Camera"
    assert observation.data["resolution"] == {
        "width": 640,
        "height": 480,
    }
    assert observation.data["position"] == {
        "x": 1.0,
        "y": 2.0,
        "z": 3.0,
    }


def test_camera_records_observation():
    camera = create_camera()

    observation = camera.capture()

    assert len(camera.observations) == 1
    assert camera.observations[0] == observation


def test_camera_does_not_claim_to_generate_image():
    camera = create_camera()
    observation = camera.capture()

    assert observation.data["image_generated"] is False
    assert observation.data["render_status"] == "not_rendered"


def test_disabled_camera_cannot_capture():
    config = SensorConfig(
        name="Disabled_Camera",
        sensor_type="camera",
        enabled=False,
    )
    camera = CameraSensor(config)

    with pytest.raises(RuntimeError):
        camera.capture()


def test_camera_rejects_wrong_sensor_type():
    config = SensorConfig(
        name="Wrong_Sensor",
        sensor_type="position",
    )

    with pytest.raises(ValueError):
        CameraSensor(config)
